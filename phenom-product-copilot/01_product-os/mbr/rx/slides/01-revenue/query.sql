-- Revenue (RX) — Owner: Sebastian Niewöhner
-- Source: OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY (= Looker Revenue Intelligence → Total Renewal ACV),
--         joined to CID.SALESFORCE_SCHEMA.ACCOUNT for industry.
-- Grain: month (REPORTING_MONTH). Report the last 12 complete months and the same 12 months a year earlier.
--
-- SKU scope (decided 2026-12-04)
--   RX (headline)  = CRM core + CRM add-ons
--   Messaging      = message volume SKUs (email, SMS, WhatsApp, short code) — shown as a separate row, not in RX
--   Phenom Hire    = RX-2000 — shown as a separate row, not in RX
--   Not in scope   = Scheduling, Screening, Interview Intelligence, sourcing, agents, assessments, integrations (IX-…, HSI)

-- ── 1. Monthly totals: RX ACV, paying accounts, plus Messaging and Phenom Hire ACV ──
WITH sku AS (
  SELECT column1 AS sku, column2 AS grp FROM VALUES
    -- CRM core
    ('RX-4001','RX'), ('RX-CRM-4000','RX'), ('RX-CRM-4039','RX'), ('RX-CRM-4040','RX'),
    -- CRM add-ons: departmentalization (incl. retired SKUs), Gopher, CRM API, vendor management, recruiter-initiated apply
    ('RX-CRM-4035','RX'), ('RX-CRM-4037','RX'), ('RX-CRM-4100','RX'), ('RX-CRM-4101','RX'), ('RX-CRM-4102','RX'),
    ('RX-CRM-4041','RX'), ('RX-CRM-4062','RX'), ('RX-CRM-4105','RX'),
    ('RX-CRM-4042','RX'), ('RX-CRM-4038','RX'), ('RX-CRM-4121','RX'), ('RX-2002','RX'),
    -- Messaging volumes
    ('RX-CRM-4002','MSG'), ('RX-CRM-4050','MSG'), ('RX-CRM-4051','MSG'), ('RX-CRM-4052','MSG'), ('RX-CRM-4053','MSG'),
    ('RX-CRM-4054','MSG'), ('RX-CRM-4060','MSG'), ('RX-CRM-4111','MSG'), ('RX-CRM-4055','MSG'), ('RX-CRM-4056','MSG'),
    ('RX-CRM-4057','MSG'), ('RX-CRM-4059','MSG'), ('RX-CRM-4110','MSG'),
    ('RX-2009','MSG'), ('RX-2010','MSG'), ('RX-2011','MSG'), ('RX-2022','MSG'), ('RX-2027','MSG'),
    -- Phenom Hire
    ('RX-2000','PH')
),
active AS (            -- live subscription lines at month end
  SELECT r.REPORTING_MONTH, s.grp, r.ACCOUNT_ID, r.RENEWAL_ACV
  FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY r JOIN sku s ON r.SKU = s.sku
  WHERE r.REPORTING_MONTH BETWEEN '2024-12-01' AND '2026-11-01'
    AND COALESCE(r.IS_SKU_EXITED, FALSE) = FALSE
    AND COALESCE(r.IS_PRODUCT_GROUP_CHURNED, FALSE) = FALSE
    AND COALESCE(r.RENEWAL_ACV, 0) > 0
)
SELECT REPORTING_MONTH,
       SUM(IFF(grp = 'RX',  RENEWAL_ACV, 0))           AS rx_acv,
       COUNT(DISTINCT IFF(grp = 'RX', ACCOUNT_ID, NULL)) AS rx_paying_accounts,
       SUM(IFF(grp = 'MSG', RENEWAL_ACV, 0))           AS messaging_acv,
       SUM(IFF(grp = 'PH',  RENEWAL_ACV, 0))           AS phenom_hire_acv
FROM active GROUP BY 1 ORDER BY 1;

-- ── 2. ACV movement (RX SKUs) — no active-line filters, so churned lines are counted ──
--   New business = category 'New Business' · Upsell = 'Upsell'
--   Churn        = category 'Churn / Downsell' with change type 'Churned Account'
--   Downsell     = category 'Churn / Downsell', any other change type
-- (same sku CTE, RX group only)
-- SELECT r.REPORTING_MONTH,
--        CASE WHEN r.PRODUCT_GROUP_RENEWAL_ACV_CHANGE_CATEGORY = 'New Business' THEN 'New business'
--             WHEN r.PRODUCT_GROUP_RENEWAL_ACV_CHANGE_CATEGORY = 'Upsell' THEN 'Upsell'
--             WHEN r.PRODUCT_GROUP_RENEWAL_ACV_CHANGE_CATEGORY = 'Churn / Downsell' AND r.PRODUCT_GROUP_CHANGE_TYPE = 'Churned Account' THEN 'Churn'
--             WHEN r.PRODUCT_GROUP_RENEWAL_ACV_CHANGE_CATEGORY = 'Churn / Downsell' THEN 'Downsell' END AS movement,
--        SUM(r.RENEWAL_ACV_CHANGE) AS acv_change, COUNT(DISTINCT r.ACCOUNT_ID) AS accounts
-- FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY r JOIN sku s ON r.SKU = s.sku AND s.grp = 'RX'
-- WHERE r.REPORTING_MONTH BETWEEN '2025-12-01' AND '2026-11-01' AND movement IS NOT NULL
-- GROUP BY 1, 2 ORDER BY 1, 2;

-- ── 3. RX ACV by industry (Salesforce account industry), top 5 by latest month + all other ──
-- SELECT r.REPORTING_MONTH, COALESCE(NULLIF(a.INDUSTRY, ''), 'Unknown') AS industry, SUM(r.RENEWAL_ACV) AS acv
-- FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY r JOIN sku s ON r.SKU = s.sku AND s.grp = 'RX'
-- LEFT JOIN CID.SALESFORCE_SCHEMA.ACCOUNT a ON r.ACCOUNT_ID = a.ID
-- WHERE r.REPORTING_MONTH BETWEEN '2025-12-01' AND '2026-11-01'
--   AND COALESCE(r.IS_SKU_EXITED, FALSE) = FALSE AND COALESCE(r.IS_PRODUCT_GROUP_CHURNED, FALSE) = FALSE
--   AND COALESCE(r.RENEWAL_ACV, 0) > 0
-- GROUP BY 1, 2 ORDER BY 1, 3 DESC;

-- ── 4. Customers by CRM license tier (RX-4001 CRM User Licenses, quantity per customer at month end) ──
-- Tiers (decided 2026-12-04): 1–25, 26–50, 51–99, 100–250, 251–1,000, 1,000+
-- WITH lic AS (
--   SELECT REPORTING_MONTH, ACCOUNT_ID, SUM(QUANTITY) AS licenses
--   FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY
--   WHERE REPORTING_MONTH BETWEEN '2025-12-01' AND '2026-11-01' AND SKU = 'RX-4001'
--     AND COALESCE(IS_SKU_EXITED, FALSE) = FALSE AND COALESCE(IS_PRODUCT_GROUP_CHURNED, FALSE) = FALSE
--     AND COALESCE(RENEWAL_ACV, 0) > 0
--   GROUP BY 1, 2)
-- SELECT REPORTING_MONTH,
--   SUM(IFF(licenses <= 25, 1, 0)) AS t_1_25, SUM(IFF(licenses > 25 AND licenses <= 50, 1, 0)) AS t_26_50,
--   SUM(IFF(licenses > 50 AND licenses <= 99, 1, 0)) AS t_51_99, SUM(IFF(licenses > 99 AND licenses <= 250, 1, 0)) AS t_100_250,
--   SUM(IFF(licenses > 250 AND licenses <= 1000, 1, 0)) AS t_251_1000, SUM(IFF(licenses > 1000, 1, 0)) AS t_1000_plus,
--   COUNT(*) AS customers, SUM(licenses) AS licenses
-- FROM lic GROUP BY 1 ORDER BY 1;

-- ── 5. Upsell breakdown (RX SKUs, rows in category 'Upsell') ──
--   More licenses = PRODUCT_GROUP_QUANTITY_MOVEMENT 'Quantity Increase'
--   Add-on added  = 'Product Added'
--   Price increase at renewal = any other row with PRODUCT_GROUP_RENEWAL_ACV_MOVEMENT 'ACV Increase' (same or fewer licenses)
--   The three ACV rows sum to Upsell ACV in section 2. A customer can appear in more than one row.
-- SELECT r.REPORTING_MONTH,
--   CASE WHEN r.PRODUCT_GROUP_QUANTITY_MOVEMENT = 'Quantity Increase' THEN 'More licenses'
--        WHEN r.PRODUCT_GROUP_QUANTITY_MOVEMENT = 'Product Added' THEN 'Add-on added'
--        WHEN r.PRODUCT_GROUP_RENEWAL_ACV_MOVEMENT = 'ACV Increase' THEN 'Price increase at renewal'
--        ELSE 'Other' END AS upsell_type,
--   COUNT(DISTINCT r.ACCOUNT_ID) AS customers, SUM(r.RENEWAL_ACV_CHANGE) AS acv
-- FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY r JOIN sku s ON r.SKU = s.sku AND s.grp = 'RX'
-- WHERE r.REPORTING_MONTH BETWEEN '2025-12-01' AND '2026-11-01'
--   AND r.PRODUCT_GROUP_RENEWAL_ACV_CHANGE_CATEGORY = 'Upsell'
-- GROUP BY 1, 2 ORDER BY 1, 2;
