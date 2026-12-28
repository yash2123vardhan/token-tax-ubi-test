-- Which past tax increases were largest, in war and in peace?
SELECT law, year, president, CASE war_period WHEN 1 THEN 'war years' ELSE 'other years' END AS period, pct_gdp_first_year,
       RANK() OVER (PARTITION BY war_period ORDER BY pct_gdp_first_year DESC) AS rank_in_period     -- window function
FROM tax_laws
QUALIFY rank_in_period <= 4
ORDER BY war_period DESC, rank_in_period;
