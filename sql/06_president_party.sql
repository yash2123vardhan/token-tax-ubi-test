-- Did Democratic or Republican presidents sign larger tax increases, outside the war years?
SELECT president_party, COUNT(*) AS laws, ROUND(AVG(pct_gdp_first_year), 2) AS avg_pct_gdp, MAX(pct_gdp_first_year) AS largest_pct_gdp
FROM tax_laws WHERE war_period = 0 GROUP BY president_party ORDER BY president_party;
