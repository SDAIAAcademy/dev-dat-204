-- Approved amounts by provider for the month (provider relations' statements).
SELECT provider_id, COUNT(*) AS approved_requests, SUM(approved_amount) AS approved_total
FROM core.fct_requests WHERE decision IN ('approved', 'partial')
GROUP BY provider_id
