-- How much would a token tax raise at different rates in 2026?
WITH base AS (
  SELECT MAX(value) FILTER (key = 'all_2026') * MAX(value) FILTER (key = 'us_share') / 100 AS taxable_bn FROM ai_revenue),
     rates AS (SELECT UNNEST([2, 5, 10, 25, 50, 100]) AS rate_pct),
     r AS (SELECT rate_pct, rate_pct / 100.0 * taxable_bn * 0.9 / (1 + rate_pct / 100.0) AS raises_bn FROM rates, base)  -- 10% avoided, elasticity 1
SELECT rate_pct, ROUND(raises_bn, 2) AS raises_bn,
       ROUND(raises_bn * 1e9 / (SELECT value FROM ubi_cost_inputs WHERE key = 'adults') / 12, 2) AS dollars_per_adult_per_month
FROM r ORDER BY rate_pct;
