SELECT claim_id, member_id, provider_id,
       CAST(service_date AS DATE) AS service_date,
       CAST(submitted_date AS DATE) AS submitted_date,
       CAST(received_date AS DATE) AS received_date,
       claim_type, NULLIF(dx_code, '') AS dx_code,
       CAST(amount_billed AS DECIMAL(12, 2)) AS amount_billed,
       CAST(amount_allowed AS DECIMAL(12, 2)) AS amount_allowed,
       currency, status
FROM raw.claims
