"""Lab 3.2: a 28-day replay of the pipeline's run events, three signals computed from them, and
alert rules that route what the signals find.

Signals per dataset and batch day, all read from the events:
  freshness  hours between the expected completion and the COMPLETE event
  volume     the outputStatistics row count against the previous day or the same weekday
  schema     columns added, removed or retyped in the schema facet
The replay holds three real incidents (the solutions list them) among ordinary noise: Fridays
are quiet, one weekly table is rebuilt late on purpose, and a harmless column is added once.
"""
from __future__ import annotations

import datetime as dt
import fnmatch
import random
import statistics
import uuid

from .gen import DAYS, START, seed_of
from .pipe import Lineage
from .util import read_jsonl

ASSETS = ["raw.members", "raw.providers", "raw.claims", "raw.claim_lines", "stg.members", "stg.providers",
          "stg.claims", "stg.claim_lines", "core.fct_claims", "mart.member_months", "mart.cost_pmpm",
          "mart.provider_payments", "feat.provider_risk"]
BASE_ROWS = {"raw.members": 4011, "raw.providers": 60, "raw.claims": 690, "raw.claim_lines": 1730,
             "stg.members": 4011, "stg.providers": 60, "stg.claims": 690, "stg.claim_lines": 1730,
             "core.fct_claims": 690, "mart.member_months": 3, "mart.cost_pmpm": 3, "mart.provider_payments": 60,
             "feat.provider_risk": 60}
DAILY = {"raw.claims", "raw.claim_lines", "stg.claims", "stg.claim_lines", "core.fct_claims"}
SCHEMA = {"raw.providers": ["provider_id", "provider_type", "region", "network_tier", "contract_start"],
          "stg.claims": ["claim_id:VARCHAR", "member_id:VARCHAR", "provider_id:VARCHAR", "service_date:DATE",
                         "received_date:DATE", "amount_billed:DECIMAL(12,2)", "amount_allowed:DECIMAL(12,2)"]}
EXPECTED_HOUR = 5  # every table is expected by the fifth hour of the batch day (UTC in the replay)


def replay(labdir, variant: str = "A0") -> dict:
    """Write runs/replay.jsonl: one START and one COMPLETE per asset per batch day."""
    rng = random.Random(seed_of(variant, "replay"))
    out = labdir / "runs" / "replay.jsonl"
    if out.exists():
        out.unlink()
    incidents = {"late": 19, "volume": 24, "schema": 21}
    for d in range(1, DAYS + 1):
        date = START + dt.timedelta(days=d - 1)
        friday = date.weekday() == 4
        minute = 150 + rng.randint(0, 20)
        for i, a in enumerate(ASSETS):
            minute += rng.randint(2, 6)
            delay = 0
            if a == "mart.provider_payments" and d == incidents["late"]:
                delay = 8 * 60  # a retried upstream step: the payments table lands eight hours late
            if a == "mart.member_months" and date.weekday() == 6:
                delay = 4 * 60  # rebuilt with the weekly enrolment refresh: late every Sunday, by design
            t_end = dt.datetime.combine(date, dt.time()) + dt.timedelta(minutes=minute + delay)
            t_start = t_end - dt.timedelta(minutes=2)
            rows = BASE_ROWS[a]
            if a in DAILY:
                rows = int(rows * (0.45 if friday else 1.0) * rng.uniform(0.95, 1.05))
                if a.endswith("claims") or a == "core.fct_claims" or a.endswith("claim_lines"):
                    if d == incidents["volume"]:
                        rows = int(rows * 0.74)  # one region's feed missing
            fields = None
            if a in SCHEMA:
                cols = list(SCHEMA[a])
                if a == "raw.providers" and d >= 12:
                    cols.append("directory_note")  # a harmless new column from the provider directory
                if a == "stg.claims" and d >= incidents["schema"]:
                    cols = [c.replace("amount_allowed:DECIMAL(12,2)", "amount_allowed:VARCHAR") for c in cols]
                fields = [(c.split(":")[0], c.split(":")[1] if ":" in c else "VARCHAR") for c in cols]
            clock_s = iter([t_start, t_end])
            lin = Lineage(labdir, {"namespace": "claims-platform", "lineage": {"enabled": True, "path": "runs/replay.jsonl"}},
                          clock=lambda: next(clock_s).strftime("%Y-%m-%dT%H:%M:00Z"))
            rid = str(uuid.UUID(int=rng.getrandbits(128), version=4))
            lin.emit("START", a, rid)
            lin.emit("COMPLETE", a, rid, outputs=[lin.ds(a, fields, rows)])
    return incidents


def signals(labdir) -> list[dict]:
    """One row per dataset per batch day: lateness in hours, row count, schema changes."""
    ev = [e for e in read_jsonl(labdir / "runs" / "replay.jsonl") if e["eventType"] == "COMPLETE"]
    rows, last_schema = [], {}
    for e in ev:
        o = e["outputs"][0]
        t = dt.datetime.strptime(e["eventTime"], "%Y-%m-%dT%H:%M:%SZ")
        day_ = t.date()
        late_h = round((t - dt.datetime.combine(day_, dt.time(EXPECTED_HOUR))).total_seconds() / 3600, 1)
        fields = [(f["name"], f["type"]) for f in (o.get("facets", {}).get("schema", {}).get("fields") or [])]
        change = []
        if fields and o["name"] in last_schema:
            old = dict(last_schema[o["name"]])
            new = dict(fields)
            change += [f"added {c}" for c in new if c not in old]
            change += [f"removed {c}" for c in old if c not in new]
            change += [f"retyped {c}" for c in new if c in old and old[c] != new[c]]
        if fields:
            last_schema[o["name"]] = fields
        rows.append({"dataset": o["name"], "day": day_, "late_hours": max(late_h, 0.0),
                     "rows": o["outputFacets"]["outputStatistics"]["rowCount"], "schema_change": change})
    return rows


def evaluate(labdir, cfg: dict) -> dict:
    """Apply alerts.yml to the signals. Returns pages, grouped and routed."""
    sig = signals(labdir)
    by_ds: dict[str, dict] = {}
    for s in sig:
        by_ds.setdefault(s["dataset"], {})[s["day"]] = s
    alerts = []
    for rule in cfg.get("alerts") or []:
        pat = rule.get("datasets", "*")
        pats = pat if isinstance(pat, list) else [pat]
        for ds, days in by_ds.items():
            if not any(fnmatch.fnmatch(ds, p) for p in pats):
                continue
            for d, s in sorted(days.items()):
                why = None
                if rule["signal"] == "freshness" and s["late_hours"] > float(rule.get("late_after_hours", 1)):
                    why = f"{s['late_hours']} h late"
                elif rule["signal"] == "volume":
                    step = 7 if rule.get("compare", "previous_day") == "same_weekday" else 1
                    prev = [days.get(d - dt.timedelta(days=step * k)) for k in range(1, int(rule.get("periods", 1)) + 1)]
                    prev = [p["rows"] for p in prev if p]
                    if prev:
                        base = statistics.median(prev)
                        ratio = s["rows"] / base if base else 1.0
                        if ratio < 1 - float(rule.get("drop_more_than", 0.2)):
                            why = f"rows {ratio:.2f} of baseline"
                elif rule["signal"] == "schema" and s["schema_change"]:
                    kinds = rule.get("changes", "any_change")
                    ch = s["schema_change"] if kinds == "any_change" else [c for c in s["schema_change"] if not c.startswith("added")]
                    if ch:
                        why = "; ".join(ch)
                if why:
                    alerts.append({"day": d, "dataset": ds, "signal": rule["signal"], "why": why})
    # group: one page per signal and day for the most upstream dataset, when grouping is on
    order = {a: i for i, a in enumerate(ASSETS)}
    pages = []
    if (cfg.get("grouping") or {}).get("by") == "upstream":
        seen = set()
        for a in sorted(alerts, key=lambda x: (x["day"], x["signal"], order.get(x["dataset"], 99))):
            k = (a["day"], a["signal"])
            if k in seen:
                continue
            seen.add(k)
            pages.append(a)
    else:
        pages = sorted(alerts, key=lambda x: (x["day"], order.get(x["dataset"], 99)))
    routes = cfg.get("routes") or {}
    default = cfg.get("default_route", "claims data lead")
    for p in pages:
        p["to"] = default
        for team, spec in routes.items():
            if any(fnmatch.fnmatch(p["dataset"], x) for x in (spec.get("datasets") or [])):
                p["to"] = team
                break
    return {"alerts": alerts, "pages": pages}
