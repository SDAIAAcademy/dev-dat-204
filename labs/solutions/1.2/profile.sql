-- Lab 1.2 reference profile of the four claims tables (variant A0).
-- Run with:  uv run kit/dq.py sql 1.2 profile.sql
-- Each query is named by a comment; the proposals in proposals.md cite these numbers.

-- 1. Column profile of raw.claims: rows, distinct keys, empty values per column
SELECT COUNT(*) AS rows_, COUNT(DISTINCT claim_id) AS distinct_claims,
       COUNT(*) FILTER (WHERE dx_code IS NULL OR dx_code = '') AS no_dx,
       COUNT(*) FILTER (WHERE currency IS NULL OR currency = '') AS no_currency,
       COUNT(*) FILTER (WHERE member_id IS NULL OR member_id = '') AS no_member
FROM raw.claims;

-- 2. Uniqueness: claim codes that appear more than once, and the extra rows
SELECT COUNT(*) AS repeated_claims, SUM(n - 1) AS extra_rows
FROM (SELECT claim_id, COUNT(*) AS n FROM raw.claims GROUP BY claim_id HAVING COUNT(*) > 1);

-- 3. Value profile: the spellings of the currency column
SELECT currency, COUNT(*) AS rows_ FROM raw.claims GROUP BY currency ORDER BY rows_ DESC;

-- 4. Relationship: claims whose member is not in the member table
SELECT COUNT(*) AS orphan_claims, COUNT(DISTINCT c.member_id) AS unknown_members
FROM raw.claims c LEFT JOIN raw.members m ON m.member_id = c.member_id
WHERE m.member_id IS NULL;

-- 5. Relationship: lines whose claim is not in the claims table
SELECT COUNT(*) AS orphan_lines FROM raw.claim_lines l
WHERE NOT EXISTS (SELECT 1 FROM raw.claims c WHERE c.claim_id = l.claim_id);

-- 6. Rule within a row: allowed above billed, and service after submission
SELECT COUNT(*) FILTER (WHERE CAST(amount_allowed AS DOUBLE) > CAST(amount_billed AS DOUBLE)) AS allowed_above_billed,
       COUNT(*) FILTER (WHERE CAST(service_date AS DATE) > CAST(submitted_date AS DATE)) AS service_after_submission,
       COUNT(*) FILTER (WHERE CAST(received_date AS DATE) - CAST(submitted_date AS DATE) > 30) AS received_after_30_days
FROM raw.claims;

-- 7. Rule within a row: a line's amount against quantity times unit price
SELECT COUNT(*) AS lines_off FROM raw.claim_lines
WHERE ROUND(CAST(qty AS INTEGER) * CAST(unit_price AS DOUBLE), 2) <> CAST(line_amount AS DOUBLE);

-- 8. Across tables: claims whose billed amount is not the sum of their lines
SELECT COUNT(*) AS claims_off FROM (
  SELECT c.claim_id, MIN(CAST(c.amount_billed AS DOUBLE)) AS billed, SUM(CAST(l.line_amount AS DOUBLE)) AS lines_total
  FROM (SELECT DISTINCT claim_id, amount_billed FROM raw.claims) c
  JOIN raw.claim_lines l ON l.claim_id = c.claim_id GROUP BY c.claim_id)
WHERE ABS(billed - lines_total) > 0.005;

-- 9. Dependency: the share of empty diagnosis codes by provider, before and after mid-month
SELECT provider_id,
       ROUND(AVG(CASE WHEN dx_code IS NULL OR dx_code = '' THEN 1.0 ELSE 0.0 END) FILTER (WHERE CAST(received_date AS DATE) < DATE '2026-03-15'), 3) AS empty_before,
       ROUND(AVG(CASE WHEN dx_code IS NULL OR dx_code = '' THEN 1.0 ELSE 0.0 END) FILTER (WHERE CAST(received_date AS DATE) >= DATE '2026-03-15'), 3) AS empty_after
FROM raw.claims GROUP BY provider_id ORDER BY empty_after DESC LIMIT 3;

-- 10. Column profile of raw.members: birth years out of range, and members held twice
SELECT COUNT(*) FILTER (WHERE CAST(birth_year AS INTEGER) < 1900 OR CAST(birth_year AS INTEGER) > 2026) AS bad_birth_year,
       (SELECT COUNT(*) FROM (SELECT member_id FROM raw.members GROUP BY member_id HAVING COUNT(*) > 1)) AS members_twice,
       (SELECT COUNT(*) FROM (SELECT member_id FROM raw.members GROUP BY member_id HAVING COUNT(DISTINCT plan_code) > 1)) AS members_two_plans
FROM raw.members;
