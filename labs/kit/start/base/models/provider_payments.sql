-- What the payment run pays each provider: approved claims, settled on their lines at the
-- network tier's rate.
SELECT provider_id, network_tier, COUNT(*) AS claims,
       ROUND(SUM(lines_total * CASE network_tier WHEN 'T1' THEN 0.95 WHEN 'T2' THEN 0.90 ELSE 0.85 END), 2) AS payable
FROM core.fct_claims
WHERE status = 'approved'
GROUP BY provider_id, network_tier
