# Notice to the consumers of the claims data platform

## What happened

Today's batch of claim lines (received 2026-03-28) was loaded twice for three hospitals after
the claims intake system resent the file. Their claims in today's batch show twice the line
amounts they should. The claims themselves and every other provider are correct. A quality
rule flagged it this morning; no figure has been sent outside the insurer.

## What it affects

Provider payments: today's payable amounts for the three hospitals are overstated; they are on
hold for today's batch, and all other providers can be paid. Actuarial reporting: today's cost
per member is slightly overstated; earlier days are correct. Fraud analytics: today's features
for the three hospitals (lines per claim, amounts) are wrong; please do not act on today's
scores for them.

## What to do

Payments: keep the three hospitals on hold until the corrected run. Actuarial: rerun your pack
after the corrected run. Fraud analytics: rescore the three hospitals after the corrected run.
The hospital codes are in the incident record, which your team lead can open.

## Next update

By 14:00 today, or as soon as the corrected run has published, whichever comes first.
