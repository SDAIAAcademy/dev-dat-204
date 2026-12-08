-- Lab 1.2: profile the four claims tables (raw.members, raw.providers, raw.claims,
-- raw.claim_lines) and keep every query that shows a defect. AI-off: no assistant.
-- Run with:  uv run kit/dq.py sql 1.2 profile.sql
-- One statement per query, each ending with a semicolon; a comment line first names it.

-- 0. Example (column profile): how many providers of each type, and how many have no tier
SELECT provider_type, COUNT(*) AS providers, COUNT(*) FILTER (WHERE network_tier IS NULL OR network_tier = '') AS no_tier
FROM raw.providers GROUP BY provider_type ORDER BY providers DESC;
