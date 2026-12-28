-- For each $1 of federal tax paid, how much did each group receive in benefits?
SELECT year, income_group, taxes_paid, benefits_received,
       ROUND(benefits_received / taxes_paid, 2) AS received_per_dollar_paid,
       ROUND(100.0 * benefits_received / income, 1) AS received_pct_of_income, tax_rate AS paid_pct_of_income
FROM taxes_and_benefits WHERE taxes_paid IS NOT NULL ORDER BY income_group, year;
