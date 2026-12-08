# Proposed rules from the profile (reference, variant A0)

The counts are those of the default data (variant A0). A cohort's variant has other counts, and
for that variant the defects are planted at other providers: the evidence must come from
your own queries.

| Rule | Element | Dimension | Threshold | Defect it catches | Evidence |
|---|---|---|---|---|---|
| P1 | claims.claim_id | uniqueness | at most 0.5% repeated in the newest batch | a re-sent claim paid twice | query 2: 37 claim codes appear twice (37 extra rows of 18,708) |
| P2 | claims.member_id | consistency | at most 0.5% unknown members per batch | claims of members the platform does not hold | query 4: 52 claims name 52 member codes absent from the member table |
| P3 | claim_lines.claim_id | consistency | at most 0.5% orphan lines per batch | lines without a claim, paid nowhere or counted twice | query 5: 18 lines have no claim |
| P4 | claims.amount_allowed | consistency | at most 1% per batch; zero at payment | paying more than was billed | query 6: 29 claims allow more than they bill |
| P5 | claims.service_date | validity | at most 0.5% per batch | a service dated after its claim was submitted | query 6: 23 claims |
| P6 | claims.submitted_date | timeliness | at most 5% received more than 30 days after submission | late claims that miss the month they belong to | query 6: 469 claims (2.5%), so 5% is a tolerance, not a target |
| P7 | claims.currency | validity | at most 0.5% not exactly 'SAR' | amounts that a join on currency drops | query 3: 12 written 'sar' and 9 empty |
| P8 | claim_lines.line_amount | consistency | at most 0.5% per batch | a line total that is not quantity times price | query 7: 41 lines |
| P9 | claims.amount_billed | consistency | at most 1% of claims per batch | a claim total that differs from its lines | query 8: 64 claims |
| P10 | claims.dx_code | completeness | at most 3% empty per batch, and per provider | a clinic that stopped sending diagnoses | query 1: 280 empty overall (1.5%), which hides query 9: one clinic went from 1.1% to 49.5% empty from 15 March |
| P11 | members.birth_year | validity | at most 0.1% outside 1900 to 2026 | placeholder years that skew age bands | query 10: 17 members |
| P12 | members.member_id | uniqueness | none: a count rule, must be 0 | a member held twice with two plans | query 10: 11 members, each with two plans |

Two notes for the discussion:

- P10 shows why a profile of the whole table is not enough: 1.5% looks healthy, but the
  dependency query by provider and period finds the clinic. A rule on completeness needs a
  per-provider breakdown, or a batch scope that is small enough to see it.
- P6 sets the threshold above today's rate on purpose: the rule should fire when lateness gets
  worse, not every day. The data quality analyst who owns the rule reviews the threshold.
