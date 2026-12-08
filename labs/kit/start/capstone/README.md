# The prior-approval pipeline (capstone)

Providers ask the health insurer for approval before an expensive service; clinical reviewers
decide. This pipeline loads four feeds (members, providers, requests, decisions) into DuckDB
with Dagster and serves two consumers: the utilisation review report (turnaround by service)
and the provider statement extract (approved amounts by provider). All data is synthetic.

It is provided with no quality rules, no contract, lineage switched off and no runbook. Your
capstone adds them; see the capstone brief on the course page. The four feeds are the files in
`data/raw`: the provided files, or the ones your trainer gave your cohort. They hold defects of
their own: finding them is part of the work. `ci/contract_check.py` is the same contract checker as
in lab 2.4, for your workflow to call. Run the pipeline from the course's labs folder:

    uv run kit/dq.py run capstone

Commit your work in this repository and push it to your own public GitHub repository.
