-- When did the top and lowest income tax rates change, and by how much?
WITH r AS (
  SELECT year, top_rate, lowest_rate, LAG(top_rate) OVER (ORDER BY year) AS top_before, LAG(lowest_rate) OVER (ORDER BY year) AS lowest_before
  FROM income_tax_rates)
SELECT year, top_before, top_rate, ROUND(top_rate - top_before, 2) AS top_change, lowest_before, lowest_rate,
       ROUND(lowest_rate - lowest_before, 2) AS lowest_change
FROM r WHERE top_rate <> top_before OR lowest_rate <> lowest_before ORDER BY year;
