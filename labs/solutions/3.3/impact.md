# Impact list (reference, variant A0)

Origin: the claims intake feed of 2026-03-28 for provider PV-027 (a pharmacy). Its new lines
carry unit prices about a hundred times their usual level (median 24,445.00 against about 255
on the days before; 14 lines on 8 claims), and the claim totals were built from those lines.
The defect entered the platform at raw.claim_lines and raw.claims, loaded by the run with batch
day 2026-03-28 (events 33 to 38). No rule fired: each line is still quantity times price, and
each claim still equals the sum of its lines, so the rules on consistency within the feed pass.

| Asset or job | Affected | Evidence |
|---|---|---|
| raw.claim_lines | now | events 33 and 37, batch 2026-03-28; the median price query by day |
| raw.claims | now | event 38; 8 claims of PV-027 on 2026-03-28 total 676,391 billed |
| stg.claim_lines | now | downstream of raw.claim_lines (lineage --downstream raw.claim_lines) |
| stg.claims | now | downstream of raw.claims |
| core.fct_claims | now | 6 approved claims of PV-027 today carry 540,626 in lines, against 212,447 for its 236 claims before |
| mart.provider_payments | now | PV-027 payable month to date is 677,765.95, about 3.5 times what it was before today's batch |
| mart.cost_pmpm | now | reads core.fct_claims (event 57); the allowed cost per member includes the inflated claims |
| feat.provider_risk | now | reads core.fct_claims (event 56); PV-027's average billed amount and line amount are inflated |
| mart.member_months | not affected | reads members only; not downstream of the claims tables |
| consumers/provider_payment_run | now | read mart.provider_payments after the run of 2026-03-28 (events 61 and 62): the payment file holds the error; hold it |
| consumers/actuarial_monthly_pack | now | read mart.cost_pmpm after the run of 2026-03-28 (events 59 and 60): its figures must be rerun once fixed |
| consumers/fraud_scoring_job | at the next run | last read feat.provider_risk before the run of 2026-03-28 (events 31 and 32); it will score PV-027 on inflated features unless the fix comes first |

Next steps, with separation of duties: the claims data lead asks the claims intake team (the
producer) to resend PV-027's batch of 2026-03-28; the platform engineer on duty does not edit
amounts by hand. Provider payments decide whether to hold the file; actuarial reporting reruns
its pack after the corrected run; fraud analytics is told before its next scoring. A rule that
compares a provider's unit prices with its own recent median is proposed to the rule owner.
