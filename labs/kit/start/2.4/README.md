# Claims feed contract

The contract between the claims intake system (producer) and the claims data platform
(consumer), in contracts/claims_feed.odcs.yaml. Every change goes through a branch and the
contract workflow, which validates the file and compares it with main: breaking changes are
rejected, and the version must move by the step the changes need (MAJOR for breaking, MINOR
for compatible, PATCH for wording only).

Two producer changes wait on branches: change-a and change-b.
