SELECT request_id, decision, CAST(decision_date AS DATE) AS decision_date, reviewer_role,
       CAST(approved_amount AS DECIMAL(12, 2)) AS approved_amount
FROM raw.decisions
