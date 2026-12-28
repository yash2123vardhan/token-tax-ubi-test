-- Did new taxes raise as much as predicted?
SELECT tax, year, period, predicted AS predicted_musd, actual AS actual_musd, ROUND(100 * actual / predicted) AS actual_pct_of_predicted, like_for_like
FROM revenue_actual ORDER BY actual_pct_of_predicted;
