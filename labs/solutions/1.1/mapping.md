# Mapping: defect, dimension, check, where it runs, severity (reference)

The dimensions are the six of the national Data Management and Personal Data Protection
Standards (Data Quality domain). More than one answer can be defended for some lines: the
reasons say why this one is the reference.

| # | Dimension | Check (what it compares) | Where | Severity |
|---|---|---|---|---|
| 1 | uniqueness | count of rows per claim code in the batch is 1 | staging | quarantine |
| 2 | consistency | every claim's member code exists in the member table | staging | quarantine |
| 3 | validity | service date is on or before the submitted date | staging | warn |
| 4 | completeness | rows per provider per batch day against the same weekday's usual count | monitor | warn |
| 5 | consistency | allowed amount is at most the billed amount | core | block |
| 6 | timeliness | batch completion time against the agreed latency | monitor | warn |
| 7 | consistency | the claim's billed amount equals the sum of its line amounts | core | warn |
| 8 | accuracy | the platform's tier against the tier in the signed agreement (the source of truth) | monitor | warn |

Reasons for the lines that are often argued:

- 1: duplicates are moved aside (quarantine) so the rest of the batch can publish; a whole
  batch is not blocked for a few repeated rows.
- 3: a service after its submission is impossible as a sequence of dates: validity. Accuracy
  would need a trusted record of the real service date.
- 4: a missing provider is seen only across runs, so it is a monitor on volume, not a row check.
- 5: allowed above billed would be paid, so it blocks publication of the payment tables.
- 8: accuracy is agreement with the real world or a trusted source; only the agreement can
  say which tier is right, so this check runs against a reference list, not within the feed.
