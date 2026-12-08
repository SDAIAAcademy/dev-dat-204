-- Days from request to decision, by service type and urgency (utilisation review).
SELECT service_type, urgency, COUNT(*) AS requests, COUNT(decision) AS decided,
       ROUND(AVG(days_to_decision), 2) AS avg_days, MAX(days_to_decision) AS max_days
FROM core.fct_requests GROUP BY service_type, urgency
