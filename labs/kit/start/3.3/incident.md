# Message from the provider payments team

> Today's payment file shows {provider} owed far more than yesterday, for only a handful of new
> claims: the unit prices on its new lines look about a hundred times their usual level. Nothing
> else in the file looks odd. We have not sent the payment yet. Which other teams and tables
> have this problem, and since when?

The claims data lead asks you for an impact list before the next run: the origin of the defect,
every table and job it reached, and for each whether it is affected now or will be at the next
run. Use the lineage events (uv run kit/dq.py lineage 3.3 ...) and queries on the warehouse
(uv run kit/dq.py sql 3.3 "...") to show it. Counts only: no member or claim identifier in your
list.
