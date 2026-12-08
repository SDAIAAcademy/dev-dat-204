SELECT request_id, member_id, provider_id, CAST(request_date AS DATE) AS request_date, service_type, urgency,
       CAST(estimated_cost AS DECIMAL(12, 2)) AS estimated_cost
FROM raw.requests
