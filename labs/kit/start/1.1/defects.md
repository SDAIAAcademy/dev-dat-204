# Eight defects the claims data lead wrote down last quarter

Each line describes something that went wrong in the claims feed or in the tables built from
it. For each, decide in mapping.md: the quality dimension, the check that would catch it inside
the pipeline (what it compares, in one line), where the check runs (ingest, staging, core,
publish, or a monitor that watches runs), and whether it should warn, block or quarantine.

1. A claim arrives twice because the intake system re-sent a batch after a timeout.
2. Some claims refer to a member code that the member table does not hold.
3. A pharmacy claim's service date is three days after the day it was submitted.
4. One provider's claims stop arriving for a whole batch day.
5. The amount allowed on a claim is larger than the amount the provider billed.
6. The daily batch lands thirty hours after the time agreed with the claims intake team.
7. The line amounts of a claim do not add up to the claim's billed amount.
8. A provider's network tier in the platform differs from the tier in its signed network agreement.
