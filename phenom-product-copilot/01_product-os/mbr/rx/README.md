# RX WBR — how we work on it

One deck, one folder per slide. Each PM owns a set of slides and only edits those folders. `build.py` assembles everything into one HTML deck.

```
mbr/rx/
  definitions.md       shared definitions every slide uses (the lead edits this)
  deck.json            sections and slide order (the lead edits this)
  shell.html           layout, charts, sidebar (the lead edits this)
  build.py             builds dist/rx-wbr.html
  slides/NN-<slide>/   the 19 key slides, numbered in deck order (01-revenue … 19-product-feedback)
    slide.md           title, owner, status, question, Data source panel text, owner notes
    query.sql          the Snowflake query behind the numbers
    data.json          the numbers: chart series and breakdown tables
  backlog/<slide>/     parked slides, same format, not in the presented deck
  *.sql                shared base queries behind several slides (north_star_*, profile_*): one row per day
  *_refresh.py         turn the shared tables into data.json (north_star_refresh: 02/03/15, profile_refresh: 08/09/10)
  pipeline/            load the shared Snowflake tables CID.KPI_SCHEMA.RX_MBR_* and copy them locally (see its README)
  overlays/            customer-level tables (account names) merged into the built deck
  dist/                built deck + dated shareable copy (not committed)
```

**Where the data comes from.** Slides 02, 03, 08–11 and 15 read shared tables in Snowflake (`CID.KPI_SCHEMA.RX_MBR_*`), loaded one day per row by `pipeline/`. Query them directly for your own analysis; the tables, their grain, how to top them up and how to refresh the slides are in [`pipeline/README.md`](pipeline/README.md). Sources, gaps and query patterns: `01_product-os/knowledge/recruiter-hub/data-context.md`.

## Build and view

```bash
python3 01_product-os/mbr/rx/build.py                  # key slides → 01_product-os/mbr/rx/dist/rx-wbr.html
python3 01_product-os/mbr/rx/build.py --with-backlog   # adds backlog/ at the end as "To Be Discussed"
python3 01_product-os/mbr/rx/build.py --check          # validate all slides, write nothing
```

Open `dist/rx-wbr.html` in a browser. Each build also writes **`dist/rx-wbr-share-<date>.html`**: one self-contained file (chart libraries and fonts built in) that you can send by Slack or email and open offline. The first build downloads those libraries once into `dist/.cache`. The build stops and names the slide if a `slide.md` or `data.json` is broken, or if a folder number does not match its position in `deck.json`.

## Who owns what

Set `owner:` in each slide's `slide.md`. The owner shows on the slide next to Data source.

| Section | Slides | Owner |
|---|---|---|
| Go to Market | 01 Revenue | Sebastian Niewöhner |
| North Star | 02 North Star — Adoption · 03 North Star — Impact | TBD |
| Adoption (Platform) | 04 Active Accounts · 05 Active Users · 06 Recruiter Retention · 07 License Coverage | TBD |
| Adoption (Profile) | 08 Profile Action Rate · 09 Profile Usage · 10 Profile Effort · 11 Profile Corrections | TBD |
| Adoption (Key Capabilities) | 12 Notes · 13 Projects · 14 Tasks (all later) | TBD |
| System of Record | 15 Status Changes in Phenom · 16 Pipeline Coverage (later) | TBD |
| Quality & Support | 17 Defects · 18 Service Requests · 19 Product Feedback | Sebastian Niewöhner |

Parked slides live in [`backlog/`](./backlog/) and are not part of the presented deck.

## Working on your slide

1. Pull `main` and work on your own branch from it. Reviewing your slides? Start with [`REVIEW-KICKOFF.md`](REVIEW-KICKOFF.md).
2. Edit only your slides' folders:
   - **`slide.md`** — keep the front matter (`title`, `section`, `owner`, `status: draft | live | parked`, optional `tag: Later`). Under **Question** write the one-line question the slide answers. Under **Data source panel** write what people see when they click Data source (a pop-up). Use the structured format of slide 04 (`### What this slide shows`, `### How we count …` as `1. **Term** — text` steps, `### Rows on this slide` table, `### Period and groups`, `### Read with care`, `### Sources` table); a panel without `###` headings still shows as plain text. Rules every slide shares go on the **Read me first** page (`intro.md`), not in each panel. **Owner notes** are for you and the team; they are not shown.
   - **`query.sql`** — the query that produces the numbers. Fully qualified tables; see `01_product-os/skills/snowflake-data-context.md`.
   - **`data.json`** — replace the mock numbers with the query output. Keep the structure (see below). Set `"gap": false` once the numbers are real.
3. Run `build.py --check`, open the built deck, check your slide.
4. Open a pull request into `main`. One PR per slide or per section keeps reviews small.

Changing sections, slide order, folder numbers or the layout (`deck.json`, `shell.html`) goes through the deck lead.

## Slide style (applies to every slide)

- One graph per slide, at the top. Breakdown tables below it.
- Last 6 complete weeks + last 12 complete months, this year vs same period last year.
- Every metric is a rate or a count with a goal where one exists. No volume-per-user headlines.
- Standard breakdowns: customer type (**Phenom x ATS** vs **Phenom Hire**), persona, tier (Elite, Enterprise, Strategic Majors, Majors), top-5 industry, top/bottom customers.
- No explanations on the slide. Definitions go in the Data source panel.
- Shared definitions (periods, live account, seats bought, open job, key action, the recruiter funnel and which slide uses what) live in **[definitions.md](./definitions.md)**. Use them as written; repeat the ones your slide needs in its Data source panel. Changes go through the deck lead.

## data.json format

Most slides use the weeks + months chart:

```json
{
  "chartType": "weeks-months",
  "chartUnit": "%",
  "metricLabel": "Active open jobs (%)",
  "goalValue": 50, "goalLabel": "Goal: 50%",
  "weekLabels": ["W43", "W44", "W45", "W46", "W47", "W48"],
  "monthLabels": ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"],
  "cyLabel": "This year", "pyLabel": "Same period last year",
  "cy": { "weeks": [6 values], "months": [12 values] },
  "py": { "weeks": [6 values], "months": [12 values] },
  "wmTables": [
    { "title": "By customer type", "rows": [
      { "label": "Phenom x ATS", "weeks": [...], "months": [...], "fmt": "%" },
      { "label": "Phenom Hire",  "weeks": [...], "months": [...], "fmt": "%" }
    ]}
  ],
  "rankTables": [ { "title": "Top 5 customers …", "columns": [...], "rows": [...] } ],
  "gap": true, "isNew": true
}
```

- `fmt`: `"%"` for rates; leave it out for counts. One row per table can have `"highlight": true` (the headline row).
- `info` (optional, per row): one or two plain-language sentences on what the row means and how it is calculated; shows as an (i) icon after the row label with a hover/focus popover. See `slides/04-active-accounts/refresh.py` (`ROW_INFO`).
- `keys` / `keysWeeks` / `keysMonths` (optional, per row) + slide-level `tickets`: makes the numbers clickable. Category-table rows (and `totalKeys`) carry one list of Jira keys per column; weeks-months rows one list per week and month. `tickets` = `{KEY: [summary, customer, status, created]}`. Clicking a number opens the list with links to Jira. Both live only in the local overlay (customer names), so the committed deck shows plain numbers. See `feedback_refresh.py`.
- `pods` (optional): chips at the top that filter the whole slide, e.g. `{"All": {...}, "Phenom x ATS": {...}, "Phenom Hire": {...}}`, each with its own `cy`, `py`, `wmTables`, `rankTables`. See `slides/active-users/data.json`.
- `lowerIsBetter: true` for metrics where down is good (e.g. Profile Corrections).
- `yMin` / `yMax` zoom the y-axis when values sit in a narrow band (e.g. Revenue: 23–26 in $M); `zoomY: true` fits it automatically. Leave out for rates, which start at 0.
- Monthly-only slides: leave `weekLabels` and every `weeks` array empty (see `slides/01-revenue/data.json`). Legends always read This year / Last year.
- Defects and Service Requests use `chartType: "defects"` / `"sr"` with Core and Profile tabs; Revenue uses `line-cy-py`. Copy the existing file when in doubt.

## Data rules

- **Customer analysis without names in git (changed 2026-12-05):** account-level tables (top/bottom customers, account lists, tiers, account numbers) are committed in **`overlays/<slide folder>.json`**, written by the slide's refresh script (04 `refresh.py`, 05 and 07 `build_data.py`), but every customer appears only as `acct:<Salesforce account ID>`. When you build, `build.py` swaps in the names from `02_personal-os/outputs/mbr-rx/local/account-names.json`, which it fetches from `OMNI_PROD.CORE.ACCOUNTS` (one small query, browser SSO) when the file is missing or older than 7 days, or with `--refresh-names`. No Snowflake access, or `--no-names`: the deck shows account IDs. `data.json` itself keeps placeholders (Customer A, B, …); `build.py` replaces those keys from the overlay. The built deck and the shareable copy do contain names, so share them like any customer data. Ticket-level details (Jira keys, summaries, customers on 17–19) stay in the personal overlay `02_personal-os/outputs/mbr-rx/local/<slide folder>.json` (or `$RX_MBR_LOCAL`), applied last and never committed.
- **No recruiter emails in committed files.** They live only in Snowflake and in the local working copies (`02_personal-os/outputs/mbr-rx/data/`).
- All numbers are mock until the owner replaces them. Slides still on mock data carry the **Data Gap** tag (`"gap": true` in `data.json`); set it to `false` when the numbers are real.
