-- How much richer are the 10 richest people than in March 2020?
SELECT rank, name, then_bn, now_bn, ROUND(now_bn - then_bn, 1) AS gain_bn, ROUND(now_bn / then_bn, 1) AS times_larger,
       ROUND(SUM(now_bn) OVER (ORDER BY rank), 1) AS running_total_bn
FROM rich_top10 ORDER BY rank;
