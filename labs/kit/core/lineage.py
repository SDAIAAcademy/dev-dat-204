"""Read OpenLineage run events from a JSON-lines file and answer lineage questions.

A dataset is namespace + name. A job reads its inputs and writes its outputs; the graph is
built from the latest COMPLETE (or FAIL) event of every run, so a job that never emitted an
event, or emitted it under another namespace, is not in the graph: that is the point.
"""
from __future__ import annotations

import uuid
from collections import defaultdict

from .pipe import Lineage
from .util import read_jsonl, read_yaml, table


def dsid(d: dict) -> str:
    return f"{d['namespace']}/{d['name']}"


def load(path) -> list[dict]:
    return read_jsonl(path)


def graph(events: list[dict]):
    """(job -> inputs, job -> outputs, dataset -> producing jobs, dataset -> reading jobs)."""
    ins, outs = defaultdict(set), defaultdict(set)
    for e in events:
        job = f"{e['job']['namespace']}/{e['job']['name']}"
        for d in e.get("inputs") or []:
            ins[job].add(dsid(d))
        for d in e.get("outputs") or []:
            outs[job].add(dsid(d))
        ins.setdefault(job, set())
    producers, readers = defaultdict(set), defaultdict(set)
    for j, ds in outs.items():
        for d in ds:
            producers[d].add(j)
    for j, ds in ins.items():
        for d in ds:
            readers[d].add(j)
    return ins, outs, producers, readers


def resolve(name: str, events: list[dict]) -> str:
    """Accept a bare dataset name (mart.cost_pmpm) and find its full id."""
    if "/" in name and "://" in name:
        return name
    ids = {dsid(d) for e in events for d in (e.get("inputs") or []) + (e.get("outputs") or [])}
    hits = sorted(i for i in ids if i.endswith("/" + name))
    if not hits:
        raise SystemExit(f"no dataset named {name!r} in the events")
    return hits[0]


def downstream(start: str, events: list[dict]) -> tuple[list[str], list[str]]:
    ins, outs, producers, readers = graph(events)
    seen_ds, seen_jobs, todo = set(), set(), [start]
    while todo:
        d = todo.pop()
        for j in readers.get(d, ()):
            if j in seen_jobs:
                continue
            seen_jobs.add(j)
            for o in outs.get(j, ()):
                if o not in seen_ds:
                    seen_ds.add(o)
                    todo.append(o)
    return sorted(seen_ds), sorted(seen_jobs)


def upstream(start: str, events: list[dict]) -> tuple[list[str], list[str]]:
    ins, outs, producers, readers = graph(events)
    seen_ds, seen_jobs, todo = set(), set(), [start]
    while todo:
        d = todo.pop()
        for j in producers.get(d, ()):
            if j in seen_jobs:
                continue
            seen_jobs.add(j)
            for i in ins.get(j, ()):
                if i not in seen_ds:
                    seen_ds.add(i)
                    todo.append(i)
    return sorted(seen_ds), sorted(seen_jobs)


def check(events: list[dict]) -> list[str]:
    """Gaps: datasets read but never written by a job in the events, and jobs with no outputs."""
    ins, outs, producers, readers = graph(events)
    gaps = []
    for d in sorted(readers):
        if d not in producers and not d.startswith("file://"):
            gaps.append(f"read but never produced: {d} (read by {', '.join(sorted(readers[d]))})")
    for j in sorted(ins):
        if not outs.get(j) and not any(e["eventType"] == "FAIL" for e in events if f"{e['job']['namespace']}/{e['job']['name']}" == j):
            gaps.append(f"job with no outputs (a consumer is fine): {j}")
    return gaps


def runs(events: list[dict], job: str | None = None) -> str:
    rows = []
    for k, e in enumerate(events, 1):
        name = f"{e['job']['namespace']}/{e['job']['name']}"
        if job and not name.endswith(job):
            continue
        nominal = ((e["run"].get("facets") or {}).get("nominalTime") or {}).get("nominalStartTime", "")
        rows.append([k, e["eventType"], name, e["run"]["runId"][:8], nominal[:10] or "-",
                     ", ".join(d["name"] for d in e.get("inputs") or []) or "-",
                     ", ".join(d["name"] for d in e.get("outputs") or []) or "-"])
    return table(rows, ["#", "event", "job", "run", "batch", "inputs", "outputs"])


def consume(labdir, consumer: str, clock=None) -> list[str]:
    """Run one consumer job outside the orchestrator: it reads its tables and emits its own events."""
    cfg = read_yaml(labdir / "pipeline.yml")
    cons = {c["name"]: c for c in cfg.get("consumers") or []}
    if consumer not in cons:
        raise SystemExit(f"no consumer {consumer!r}; one of {', '.join(cons)}")
    c = cons[consumer]
    lin = Lineage(labdir, {**cfg, "lineage": {**(cfg.get("lineage") or {}), "enabled": c.get("emits", True)}}, clock)
    if c.get("dataset_namespace"):
        lin.ds_ns = c["dataset_namespace"]
    rid = str(uuid.uuid4())
    import duckdb
    con = duckdb.connect(str(labdir / "warehouse.duckdb"), read_only=True)
    counts = [f"{t}: {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]} rows" for t in c.get("reads") or []]
    con.close()
    job_ns = c.get("job_namespace", "consumers")
    lin.emit("START", consumer, rid, inputs=[lin.ds(t) for t in c.get("reads") or []], job_ns=job_ns)
    lin.emit("COMPLETE", consumer, rid, inputs=[lin.ds(t) for t in c.get("reads") or []], job_ns=job_ns)
    return counts
