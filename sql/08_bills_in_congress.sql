-- Do any AI tax bills pay cash to everyone, and do they have support from both parties?
SELECT bill, sponsor, party, republican_sponsors, rate, cash_to_everyone, latest_status
FROM ai_tax_bills ORDER BY cash_to_everyone DESC, bill;
