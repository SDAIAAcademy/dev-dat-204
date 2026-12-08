-- Allowed cost per member for the month, by plan (actuarial reporting).
SELECT f.plan_code, SUM(f.amount_allowed) AS allowed_total, mm.members,
       ROUND(SUM(f.amount_allowed) / mm.members, 2) AS cost_pmpm
FROM core.fct_claims f JOIN mart.member_months mm ON f.plan_code = mm.plan_code
WHERE f.status = 'approved'
GROUP BY f.plan_code, mm.members
