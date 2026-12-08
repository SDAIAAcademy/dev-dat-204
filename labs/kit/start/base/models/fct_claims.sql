-- One row per claim row in staging, with its line totals, the member's latest plan and the
-- provider's tier.
WITH lt AS (
  SELECT claim_id, SUM(line_amount) AS lines_total, COUNT(*) AS n_lines
  FROM stg.claim_lines GROUP BY claim_id
), m AS (
  SELECT member_id, arg_max(plan_code, enrol_date) AS plan_code
  FROM stg.members GROUP BY member_id
)
SELECT c.*, m.plan_code, p.provider_type, p.network_tier, lt.lines_total, lt.n_lines
FROM stg.claims c
LEFT JOIN m ON c.member_id = m.member_id
LEFT JOIN stg.providers p ON c.provider_id = p.provider_id
LEFT JOIN lt ON c.claim_id = lt.claim_id
