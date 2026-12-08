# Timeline (reference, variant A0; T+ minutes from the start of the drill)

- T+0 R12 warns on core.fct_claims: 17 of 530 claims of today's batch have lines that do not
  add up to the billed amount. Opened the incident; I am the incident lead until handed over.
- T+2 `dq.py results 3.4`: the member warnings R09 and R10 are the standing ones; R12 is new.
- T+3 `dq.py lineage 3.4 --downstream stg.claim_lines`: R12's table feeds
  mart.provider_payments, mart.cost_pmpm and feat.provider_risk; the fraud scoring job has read
  feat.provider_risk since today's run.
- T+5 Payments asked for a yes or no. Answered: not yet safe for three hospitals; I will give a
  recommendation by T+15. The decision to hold is theirs.
- T+9 Fraud analytics' three hospitals are the same three whose claims fail R12. Told them it is
  our data, not provider behaviour: do not act on today's scores for those three.
- T+10 Query: today's lines for the three hospitals are each present twice (same claim and line
  number); 57 distinct lines arrived as 114 rows.
- T+13 Claims intake confirms a resend of the lines file. Cause found: the lines were loaded
  twice; claims were not.
- T+15 Recommendation to provider payments, in writing: hold the three hospitals' payments for
  today's batch (about 154,000 overstated across 13 approved claims), pay the rest.
- T+17 Payments accept and hold the three; the notice is sent to all three consumer teams.
- T+20 Told the data protection officer: no data left the platform and no one outside the
  consumer teams entitled to it read it; lines were duplicated, not disclosed. The officer
  assesses it against Article 20 of the Personal Data Protection Law (breach, damage or
  illegal access) and records the decision; it is not the platform team's to make.
- T+24 Fix agreed: claims intake resends a single lines file; the platform adds a uniqueness
  rule on claim and line number that quarantines repeats; a second engineer reviews the rule
  change before the rerun.
