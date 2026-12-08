-- Active members by plan: the denominator of cost per member per month.
SELECT plan_code, COUNT(DISTINCT member_id) AS members
FROM stg.members WHERE status = 'active'
GROUP BY plan_code
