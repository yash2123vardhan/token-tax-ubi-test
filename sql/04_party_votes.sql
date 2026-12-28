-- How did each party vote on every major tax increase?
SELECT t.year, v.law, v.chamber, v.yes_D, v.no_D, v.yes_R, v.no_R,
       ROUND(100.0 * v.yes_D / NULLIF(v.yes_D + v.no_D, 0)) AS democrats_yes_pct,
       ROUND(100.0 * v.yes_R / NULLIF(v.yes_R + v.no_R, 0)) AS republicans_yes_pct
FROM votes v JOIN tax_laws t USING (law)                                                            -- join
WHERE v.status = 'reported'
ORDER BY t.year, v.law, v.chamber;
