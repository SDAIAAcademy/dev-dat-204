-- Features the fraud analytics team scores providers on.
SELECT provider_id, COUNT(*) AS claims,
       ROUND(AVG(amount_billed), 2) AS avg_billed,
       ROUND(AVG(n_lines), 2) AS avg_lines,
       ROUND(AVG(lines_total / NULLIF(n_lines, 0)), 2) AS avg_line_amount,
       ROUND(AVG(CASE WHEN status = 'rejected' THEN 1.0 ELSE 0.0 END), 4) AS share_rejected
FROM core.fct_claims
GROUP BY provider_id
