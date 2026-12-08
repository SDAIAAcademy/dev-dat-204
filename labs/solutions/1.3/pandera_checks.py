"""Lab 1.3, step 5 (reference): two of the rules in a validation framework (Pandera).

Run:  uv run kit/dq.py pandera 1.3
The schema reads the whole of stg.claims, so its counts are those of the rules with scope all,
not the newest batch only.
"""
import pandera.pandas as pa

TABLE = "stg.claims"

schema = pa.DataFrameSchema(
    columns={
        # the currency rule (R06): exactly "SAR"; an empty value is a failure too, not a skip
        "currency": pa.Column(str, pa.Check.eq("SAR"), nullable=False),
    },
    checks=[
        # the allowed-versus-billed rule (R03), a check that compares two columns of each row
        pa.Check(lambda df: df["amount_allowed"] <= df["amount_billed"],
                 name="allowed_not_above_billed", element_wise=False),
    ],
)
