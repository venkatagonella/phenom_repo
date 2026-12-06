-- Status Changes in Phenom (slide 15) — runs on the shared table, no raw-table scan
-- Data: CID.KPI_SCHEMA.RX_MBR_NS_STATUS, one row per day × account, built by the row_type = 'status' rows of
-- ../../north_star_actions.sql and loaded by pipeline/load_north_star.py (pipeline/README.md). Definitions: slide.md.
-- data.json is written by ../../north_star_refresh.py (weeks = that week alone, months = calendar month, customers only).
-- Replaces Mahendra's first query (all queries/15), which needed a raw scan per window.

SELECT DATE_TRUNC('month', s.DAY)                                           AS month,
       IFF(a.ATS = 'Phenom Hire', 'Phenom Hire', 'Phenom x ATS')             AS customer_type,
       SUM(s.S_SYNCED)                                                        AS synced,
       SUM(s.S_MANUAL + s.S_BULK + s.S_REJECT + s.S_AUTOMATION + s.S_HM)     AS made_in_phenom,
       ROUND(100 * made_in_phenom / NULLIF(made_in_phenom + synced, 0), 1)    AS made_in_phenom_pct,
       ROUND(100 * SUM(s.S_MANUAL)     / NULLIF(made_in_phenom + synced, 0), 1) AS manual_pct,
       ROUND(100 * SUM(s.S_BULK)       / NULLIF(made_in_phenom + synced, 0), 1) AS bulk_pct,
       ROUND(100 * SUM(s.S_REJECT)     / NULLIF(made_in_phenom + synced, 0), 1) AS reject_pct,
       ROUND(100 * SUM(s.S_AUTOMATION) / NULLIF(made_in_phenom + synced, 0), 1) AS automation_pct,
       ROUND(100 * SUM(s.S_HM)         / NULLIF(made_in_phenom + synced, 0), 1) AS hiring_manager_pct
FROM CID.KPI_SCHEMA.RX_MBR_NS_STATUS s
JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.REFNUM = s.REFNUM AND a.ACCOUNT_STATUS = 'Customer'
GROUP BY 1, 2
ORDER BY 1, 2;
