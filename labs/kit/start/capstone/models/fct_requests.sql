-- One row per request, with its decision when there is one.
SELECT r.*, d.decision, d.decision_date, d.reviewer_role, d.approved_amount,
       d.decision_date - r.request_date AS days_to_decision
FROM stg.requests r LEFT JOIN stg.decisions d ON r.request_id = d.request_id
