-- How has the wealth of each group grown since 1989?
WITH w AS (
  SELECT "Category" AS grp, "Date" AS quarter, "Net worth" / 1e6 AS trillion,
         FIRST_VALUE("Net worth") OVER (PARTITION BY "Category" ORDER BY "Date") / 1e6 AS start_trillion,
         SUM("Net worth") OVER (PARTITION BY "Date") / 1e6 AS total_trillion
  FROM wealth_by_group)
SELECT grp, quarter, ROUND(start_trillion, 2) AS start_trillion, ROUND(trillion, 2) AS now_trillion,
       ROUND(trillion / start_trillion, 1) AS times_larger, ROUND(100 * trillion / total_trillion, 1) AS share_now_pct
FROM w WHERE quarter = (SELECT MAX("Date") FROM wealth_by_group) ORDER BY now_trillion DESC;
