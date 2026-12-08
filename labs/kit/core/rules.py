"""Quality rules: read, compile to SQL, evaluate, quarantine.

A rule file (rules.yml) holds a list `rules`. Each rule borrows the quality keys of the Open Data
Contract Standard (dimension, an operator such as mustBeLessOrEqualTo, severity) and adds the
course's own keys: asset, element, scope, owner, action. Exactly one of these says what is
measured:

  invalid_when: a SQL condition true for a bad row (metric: share of rows, or count)
  query:        a SQL query returning one number ({object} is the table being checked)
  volume:       rows in the batch divided by the median of the same weekday in earlier weeks
  distribution: share of one value in the batch minus its median share over earlier days

Results never carry a value from a row: only counts, shares and rule ids.
"""
from __future__ import annotations

import datetime as dt
import re
import statistics

OPS = {
    "mustBe": lambda v, t: v == t,
    "mustNotBe": lambda v, t: v != t,
    "mustBeGreaterThan": lambda v, t: v > t,
    "mustBeGreaterOrEqualTo": lambda v, t: v >= t,
    "mustBeLessThan": lambda v, t: v < t,
    "mustBeLessOrEqualTo": lambda v, t: v <= t,
    "mustBeBetween": lambda v, t: t[0] <= v <= t[1],
    "mustNotBeBetween": lambda v, t: not (t[0] <= v <= t[1]),
}
DIMENSIONS = {"accuracy", "completeness", "consistency", "timeliness", "validity", "uniqueness", "conformity", "coverage"}
SEVERITIES = {"warn", "block"}
ACTIONS = {"none", "quarantine"}
REF = re.compile(r"\b(raw|stg|core|mart|feat)\.([a-z_][a-z0-9_]*)\b")


def refs(sql: str) -> set[str]:
    return {f"{a}.{b}" for a, b in REF.findall(sql or "")}


def problems(rule: dict) -> list[str]:
    """What is missing or wrong in one rule (empty when the rule is complete)."""
    out = []
    rid = rule.get("id", "?")
    for k in ("id", "asset", "dimension", "severity", "owner"):
        if not rule.get(k):
            out.append(f"{rid}: no {k}")
    if rule.get("dimension") and rule["dimension"] not in DIMENSIONS:
        out.append(f"{rid}: dimension {rule['dimension']!r} is not one of {sorted(DIMENSIONS)}")
    if rule.get("severity") and rule["severity"] not in SEVERITIES:
        out.append(f"{rid}: severity must be warn or block")
    if rule.get("action", "none") not in ACTIONS:
        out.append(f"{rid}: action must be none or quarantine")
    kinds = [k for k in ("invalid_when", "query", "volume", "distribution") if rule.get(k)]
    if len(kinds) != 1:
        out.append(f"{rid}: give exactly one of invalid_when, query, volume, distribution")
    if rule.get("action") == "quarantine" and "invalid_when" not in kinds:
        out.append(f"{rid}: only an invalid_when rule can quarantine rows")
    ops = [k for k in OPS if k in rule]
    if len(ops) != 1:
        out.append(f"{rid}: give exactly one threshold operator ({', '.join(OPS)})")
    if rule.get("scope", "all") not in ("all", "batch"):
        out.append(f"{rid}: scope must be all or batch")
    return out


def threshold(rule: dict):
    for k in OPS:
        if k in rule:
            return k, rule[k]
    return None, None


def scope_sql(rule: dict, batch_column: str | None, as_of: str) -> str:
    if rule.get("scope", "all") == "batch":
        if not batch_column:
            raise ValueError(f"{rule['id']}: scope batch needs a batch column on {rule['asset']}")
        return f"{batch_column} = DATE '{as_of}'"
    return "TRUE"


def _median_prev(values: dict, d: dt.date, step: int, n: int) -> float | None:
    prev = [values.get(d - dt.timedelta(days=step * k)) for k in range(1, n + 1)]
    prev = [v for v in prev if v is not None]
    return statistics.median(prev) if prev else None


def measure(con, rule: dict, obj: str, batch_column: str | None, as_of: str) -> dict:
    """Measure one rule on table obj. Returns value, failing, total and passed (no row values)."""
    where = scope_sql(rule, batch_column, as_of)
    res = {"id": rule["id"], "asset": rule["asset"], "dimension": rule.get("dimension"),
           "severity": rule.get("severity"), "action": rule.get("action", "none"), "failing": None, "total": None}
    if rule.get("invalid_when"):
        pred = rule["invalid_when"].replace("{object}", obj)
        total = con.execute(f"SELECT COUNT(*) FROM {obj} WHERE {where}").fetchone()[0]
        bad = con.execute(f"SELECT COUNT(*) FROM {obj} WHERE ({where}) AND ({pred})").fetchone()[0]
        res.update(failing=bad, total=total)
        res["value"] = bad if rule.get("metric") == "count" else (bad / total if total else 0.0)
    elif rule.get("query"):
        v = con.execute(rule["query"].replace("{object}", obj).replace("{scope}", where)).fetchone()[0]
        res["value"] = float(v or 0)
    elif rule.get("volume"):
        vol = rule["volume"]
        col = vol.get("column", batch_column)
        rows = con.execute(f"SELECT {col}, COUNT(*) FROM {obj} WHERE {col} <= DATE '{as_of}' GROUP BY 1").fetchall()
        counts = {r[0]: r[1] for r in rows}
        d = dt.date.fromisoformat(as_of)
        step = 7 if vol.get("compare", "same_weekday") == "same_weekday" else 1
        base = _median_prev(counts, d, step, int(vol.get("periods", 3)))
        today = counts.get(d, 0)
        res.update(failing=today, total=base)
        res["value"] = (today / base) if base else 1.0
    elif rule.get("distribution"):
        dis = rule["distribution"]
        col = dis.get("date_column", batch_column)
        rows = con.execute(
            f"SELECT {col}, AVG(CASE WHEN {dis['column']} = '{dis['value']}' THEN 1.0 ELSE 0.0 END) "
            f"FROM {obj} WHERE {col} <= DATE '{as_of}' GROUP BY 1").fetchall()
        shares = {r[0]: float(r[1]) for r in rows}
        d = dt.date.fromisoformat(as_of)
        base = _median_prev(shares, d, 1, int(dis.get("days", 14)))
        res["value"] = abs(shares.get(d, 0.0) - base) if base is not None else 0.0
    op, t = threshold(rule)
    res["op"], res["threshold"] = op, t
    res["passed"] = bool(OPS[op](res["value"], t)) if op else True
    return res


def quarantine(con, rule: dict, obj: str, qtable: str, batch_column: str | None, as_of: str,
               run_id: str, classification: str) -> int:
    """Move the rows a rule finds bad from obj into qtable, labelled with the source classification."""
    where = scope_sql(rule, batch_column, as_of)
    pred = rule["invalid_when"].replace("{object}", obj)
    cols = [r[0] for r in con.execute(f"DESCRIBE {obj}").fetchall()]
    con.execute(f"CREATE TABLE IF NOT EXISTS {qtable} AS SELECT *, ''::VARCHAR AS _rule, ''::VARCHAR AS _run, "
                f"''::VARCHAR AS _classification FROM {obj} WHERE FALSE")
    con.execute(f"COMMENT ON TABLE {qtable} IS 'quarantine; classification: {classification}'")
    collist = ", ".join(cols)
    flag = f"({where}) AND ({pred})"
    con.execute(f"CREATE OR REPLACE TEMP TABLE _q AS SELECT rowid AS _rid FROM {obj} WHERE {flag}")
    n = con.execute("SELECT COUNT(*) FROM _q").fetchone()[0]
    con.execute(f"INSERT INTO {qtable} ({collist}, _rule, _run, _classification) SELECT {collist}, "
                f"'{rule['id']}', '{run_id}', '{classification}' FROM {obj} WHERE rowid IN (SELECT _rid FROM _q)")
    con.execute(f"DELETE FROM {obj} WHERE rowid IN (SELECT _rid FROM _q)")
    return n


def describe(res: dict) -> str:
    """One line for a run log: counts and shares only."""
    f, t = res.get("failing"), res.get("total")
    if isinstance(f, int) and isinstance(t, int):
        what = f"{f} of {t} rows"
    elif isinstance(f, int) and t is not None:
        what = f"{f} rows against a baseline of {t:g}"
    else:
        what = "measured"
    verdict = "pass" if res["passed"] else ("BLOCK" if res["severity"] == "block" else "WARN")
    q = f", quarantined {res['quarantined']}" if res.get("quarantined") else ""
    v = res["value"]
    shown = f"{v:.4f}" if isinstance(v, float) else str(v)
    return (f"{res['id']:<5} {res['asset']:<20} {res.get('dimension') or '':<12} {what}{q}; "
            f"{shown} {res['op']} {res['threshold']}: {verdict}")
