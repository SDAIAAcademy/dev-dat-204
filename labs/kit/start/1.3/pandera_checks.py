"""Lab 1.3, step 5: two of your rules in a validation framework (Pandera).

Write a DataFrameSchema for stg.claims that checks:
  - currency is exactly "SAR"                      (your currency rule)
  - amount_allowed is not above amount_billed      (your allowed-versus-billed rule)
Then run:  uv run kit/dq.py pandera 1.3
and compare the failing rows with the same rules in: uv run kit/dq.py results 1.3
(the kit's rules look at the newest batch only when their scope is batch; this schema reads the
whole table, so compare with a scope of all, or expect larger counts here).
"""
import pandera.pandas as pa

TABLE = "stg.claims"

raise NotImplementedError("write the schema below, then delete this line")

schema = pa.DataFrameSchema(
    columns={
        # "currency": pa.Column(str, ...),
    },
    checks=[
        # a dataframe-level check comparing two columns
    ],
)
