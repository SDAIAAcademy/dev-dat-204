SELECT member_id, plan_code, CAST(birth_year AS INTEGER) AS birth_year, region,
       CAST(enrol_date AS DATE) AS enrol_date, status, employer_group
FROM raw.members
