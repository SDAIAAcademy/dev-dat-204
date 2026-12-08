# Lab 2.4 reference steps (variant A0)

Run from the labs folder; the lab repository is labs/work/2.4 unless DAT204_WS is set.

1. `uv run kit/dq.py ci 2.4 --ref change-a` fails: two compatible changes and no version step.
   `uv run kit/dq.py ci 2.4 --ref change-b` passes: the starting rules call a type change
   compatible, and the producer stepped the version to 1.2.0, which hides the break.
2. On main, replace contracts/compat_rules.yml with the reference list (compat_rules.yml here)
   and write decision.md; commit both on main.
3. `uv run kit/dq.py ci 2.4 --ref change-b` now fails for the breaking changes. The local CI
   checks the merge of the branch into main, as a pull request is checked, so main's rules apply.
4. On change-a, set `version: 1.2.0` in contracts/claims_feed.odcs.yaml, commit, return to main.
5. `uv run kit/dq.py ci 2.4 --ref change-a` passes. `uv run kit/lab.py check 2.4`.

Separation of duties: the producer (claims intake) proposes the change on a branch; the consumer
representative (claims data platform) owns compat_rules.yml on main and reviews; the workflow
decides. Nobody merges their own change to the rules and the contract in the same step.
