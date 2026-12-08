# Post-incident review (blameless; reference, variant A0)

## Summary

On 2026-03-28 the claim lines of three hospitals were loaded twice after the claims intake
system resent its file. A consistency rule (R12) warned; the payment run was held for the
three hospitals before any payment was sent; the corrected run published the same day.

## Impact

Thirteen approved claims would have been overpaid by about 154,000 in total. Today's actuarial
figures and three providers' fraud features were wrong for part of a day. No personal data left
the platform; the data protection officer assessed whether Article 20 of the Personal Data
Protection Law required a notification, and recorded the decision.

## Timeline

See drill/timeline.md: detected at T+0, cause found at T+13, payments held at T+17, fix agreed
at T+24.

## Root cause

The intake system resends a file after a timeout, and the platform loads every file it
receives. The lines table had no rule on the uniqueness of claim and line number, and R12 was a
warning, so the duplicated lines reached the payment table.

## What went well

R12 caught the defect on the first batch. Lineage events showed within minutes which tables and
jobs were reached. Payments, actuarial and fraud analytics heard the same account at the same
time.

## What we will change

Repeats of a claim line are quarantined at staging, and R12 blocks publication of the payment
table instead of warning.

## Actions

| Action | Owner (a role) | Due (a duration from today) |
|---|---|---|
| Add a uniqueness rule on claim and line number in stg.claim_lines that quarantines repeats; a second engineer reviews it before merge | claims data lead | 3 days |
| Make R12 a blocking rule for mart.provider_payments, agreed with provider payments | claims data lead with provider payments | 1 week |
| Stop resends from loading twice: send a file identifier the platform can recognise | claims intake team | 2 weeks |
| Add the resend case to the claims feed contract (a quality rule on repeats) | claims intake team with the claims data lead | 2 weeks |
| Record the breach assessment and the evidence it rests on | data protection officer | 1 day |

Separation of duties: the engineer on duty diagnosed and recommended; provider payments decided
to hold; the producer corrected its file; a second engineer reviewed the rule change; the data
protection officer, not the platform team, decided on notification.
