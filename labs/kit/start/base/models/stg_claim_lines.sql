SELECT claim_id, CAST(line_no AS INTEGER) AS line_no, px_code, CAST(qty AS INTEGER) AS qty,
       CAST(unit_price AS DECIMAL(12, 2)) AS unit_price,
       CAST(line_amount AS DECIMAL(12, 2)) AS line_amount,
       CAST(received_date AS DATE) AS received_date
FROM raw.claim_lines
