# RX MBR data pipeline

The heavy slides (02, 03, 08–11, 15) no longer query the raw tables at refresh time. Their base data sits in shared tables in Snowflake, one row per day, loaded by the scripts in this folder. Anyone with the `ANALYTICS_USERS` role can query the tables directly.

## Shared tables (`CID.KPI_SCHEMA`, always prefixed `RX_MBR_`)

| Table | One row per | Built by (SQL in `mbr/rx/`) | Feeds | Size (Dec 2025 – Nov 2026) |
|---|---|---|---|---|
| `RX_MBR_PROFILE_PAGE_VIEWS` | profile page view (US) | `profile_page_views.sql` | 08, 09, 10, 11 | 23.2M rows, 19.3K recruiters |
| `RX_MBR_PROFILE_EDITS` | day × account × candidate × person × source | `profile_corrections.sql` | 11 | ~380K rows |
| `RX_MBR_NS_ACTIONS` | day × account × job × person (key actions) | `north_star_actions.sql` | 02, 03 | 6.2M rows |
| `RX_MBR_NS_STATUS` | day × account (status changes by actor) | `north_star_actions.sql` | 15 | 186K rows |
| `RX_MBR_NS_OPEN_JOBS` | period end × open job × registered recruiter | `north_star_open_jobs.sql` | 02, 03 | 8.5M rows (6 Sundays + 12 month ends) |
| `RX_MBR_LOAD_LOG` | loaded day / month / period per table | the scripts below | — | — |

Recruiter emails are kept (lower-cased), like the source tables. Customer type, tier and industry are not copied: join `OMNI_PROD.CORE.ACCOUNTS` on `REFNUM`.

## Scripts

| Script | What it does | Time |
|---|---|---|
| `load_north_star.py [--from D --to D] [--force]` | Actions + status per calendar month, open jobs per Sunday / month end | full year ≈ 40 min |
| `load_profile.py [--from D --to D] [--views-only \| --edits-only]` | Page views per day, edits per month | ≈ 1 min per day of views |
| `download.py [--north-star-only \| --profile-only]` | Local SQLite copies for the refresh scripts, in `02_personal-os/outputs/mbr-rx/data/` (gitignored) | ≈ 7 min |

Defaults: from 1 Dec 2025 to yesterday, skipping what `RX_MBR_LOAD_LOG` lists. A month or day is always replaced as a whole, so reruns never double rows. Login is your browser SSO (copilot MCP setup); warehouse `CID_FLASH`, 3 statements at a time (`RX_WORKERS`).

## Refresh the slides

```bash
cd 01_product-os/mbr/rx
python3 pipeline/load_north_star.py && python3 pipeline/load_profile.py     # top up to yesterday
python3 pipeline/download.py
D=../../../02_personal-os/outputs/mbr-rx/data
python3 north_star_refresh.py $D/rx-north-star.sqlite                         # slides 02, 03, 15
python3 profile_refresh.py $D/rx-profile.sqlite $D/rx-north-star.sqlite ../../../02_personal-os/outputs/mbr-rx/rx-mbr.sqlite   # 08, 09, 10
python3 slides/11-profile-corrections/refresh.py                              # 11 (reads Snowflake directly)
python3 build.py
```

## Why it is built this way (learned 2026-12-05)

- `CID_FLASH` is an **adaptive** warehouse: every statement runs at X-Small speed, but several run side by side. Parallel statements help; one big statement does not get faster.
- `RB_RECRUITER_ACTIVITY` (≈12.9B rows over four regional tables) is **unclustered**: a one-day filter still scans most of it (one day ≈ 6 min on CID_FLASH, one month ≈ 6.5 min). So the North Star and edit queries carry the day on every row and run **one month per statement**. Day by day, a year would take ≈ 36 hours.
- The MCP client stops after 120 s, so anything over a day runs from these scripts (statement timeout 1 hour), not from the chat.
- Profile page views stay one day per statement: the page logic (sessions, 30-minute gaps) is per day and the clickstream fact table is fast enough.

## Nightly update

Planned, not set up yet: a stored procedure plus a Snowflake task (07:00 Berlin, CID_FLASH) running the same SQL for the days not yet loaded. `ANALYTICS_USERS` has `CREATE TASK` on `KPI_SCHEMA` and `EXECUTE TASK` on the account. Until then, run the two load scripts by hand before a refresh.
