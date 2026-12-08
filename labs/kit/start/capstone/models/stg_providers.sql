SELECT provider_id, provider_type, region, network_tier, CAST(contract_start AS DATE) AS contract_start
FROM raw.providers
