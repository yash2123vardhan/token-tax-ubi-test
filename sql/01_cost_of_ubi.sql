-- What would a UBI cost, and how big is that next to the economy?
WITH c AS (SELECT key, value FROM ubi_cost_inputs),
     pay AS (SELECT UNNEST([500, 1000, 1500]) AS monthly),
     x AS (SELECT monthly,
                  12 * monthly * (SELECT value FROM c WHERE key = 'adults') / 1e9 AS gross_bn,
                  (SELECT SUM(value) FROM c WHERE key IN ('snap', 'credits', 'ssi', 'family')) AS replaced_bn,
                  (SELECT value FROM c WHERE key = 'gdp') AS gdp_bn
           FROM pay)
SELECT monthly, ROUND(gross_bn, 1) AS gross_bn,
       ROUND(gross_bn * (1 - 0.141) - replaced_bn, 1) AS net_bn,          -- 14.1% comes back as income tax
       ROUND(100 * (gross_bn * (1 - 0.141) - replaced_bn) / gdp_bn, 2) AS net_pct_gdp
FROM x ORDER BY monthly;
