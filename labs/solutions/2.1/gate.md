# Gate decisions for today's batch (reference, variant A0)

| Rule | Severity | Action | Why this consumer needs it | Today's result |
|---|---|---|---|---|
| R01 claim uniqueness | warn | quarantine | provider payments must not pay a re-sent claim twice; the rest of the batch can publish | 9 of 539 rows (1.67%) set aside |
| R02 known member | warn | quarantine | actuarial reporting cannot place a claim with no member in a plan; set aside until the member feed catches up | 6 of 530 rows (1.13%) set aside |
| R03 allowed not above billed | block | none | an allowed amount above the billed amount would be paid; nothing downstream of the claims may publish | 12 of 524 rows (2.29%); publication blocked |
| R11 line belongs to a claim | warn | quarantine | a line with no claim cannot be priced or paid; it waits aside until its claim arrives | not measured today: R03 stopped the run before the lines step |
| R09 and R10 on members | warn | none | known defects of the member feed, tracked by the member data steward; blocking claims would not fix them | 17 birth years; 11 members held twice |

Separation of duties: the claims data lead owns these severities and agreed the block with the
provider payments team; the engineer who wrote the rules does not release a blocked batch alone.
The blocked batch is released only after the producer resends it or the rule owner signs a
documented exception.
