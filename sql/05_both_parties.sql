-- When did a tax increase last pass with a majority of both parties in the House?
WITH h AS (
  SELECT t.year, t.law, 100.0 * yes_D / (yes_D + no_D) AS d, 100.0 * yes_R / (yes_R + no_R) AS r
  FROM votes v JOIN tax_laws t USING (law) WHERE chamber = 'House' AND v.status = 'reported')
SELECT CASE WHEN d > 50 AND r > 50 THEN 'majority of both parties' WHEN d > 50 THEN 'mostly Democrats' ELSE 'mostly Republicans' END AS passed_with,
       COUNT(*) AS laws, MIN(year) AS first_year, MAX(year) AS last_year
FROM h GROUP BY 1 ORDER BY laws DESC;
