"""The claims pipeline as Dagster assets over DuckDB, with write-audit-publish gates and run events.

pipeline.yml lists the assets. Every asset is built in two Dagster steps:
  build    writes wap.<schema>__<table>, measures its rules, moves rows to quarantine
  publish  copies the audited table to <schema>.<table>
Each rule becomes a Dagster asset check on the build step; a failed rule of severity block is a
blocking check, so the publish step and everything downstream do not run, and the published
tables keep their last good version. When lineage is enabled, each asset emits OpenLineage run
events (START, then COMPLETE or FAIL) to a JSON-lines file.
"""
from __future__ import annotations

import datetime as dt
import logging
import time
import uuid
import warnings
from pathlib import Path

import duckdb

from . import rules as R
from .util import append_jsonl, read_yaml, rel, write_text

SCHEMA_URL = "https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent"
PRODUCER = "https://github.com/SDAIAAcademy/dev-dat-204/tree/main/labs/kit"
FACET_URL = "https://openlineage.io/spec/facets/1-0-0/{}.json#/$defs/{}"
SCHEMAS = ("raw", "stg", "core", "mart", "feat", "wap", "quarantine")


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


class Lineage:
    def __init__(self, labdir: Path, cfg: dict, clock=None):
        lin = cfg.get("lineage") or {}
        self.enabled = bool(lin.get("enabled"))
        self.path = labdir / lin.get("path", "runs/events.jsonl")
        self.job_ns = cfg.get("namespace", "claims-platform")
        self.ds_ns = lin.get("dataset_namespace", "duckdb://claims-warehouse")
        self.file_ns = lin.get("file_namespace", "file://claims-intake")
        self.with_schema = bool(lin.get("schema_facet", True))
        self.clock = clock or now_iso
        self.nominal = None  # the batch day a pipeline run is for (the nominalTime run facet)

    def ds(self, name: str, fields=None, rows=None, assertions=None) -> dict:
        d = {"namespace": self.file_ns if name.endswith(".csv") else self.ds_ns, "name": name}
        facets = {}
        if fields and self.with_schema:
            facets["schema"] = {"_producer": PRODUCER, "_schemaURL": FACET_URL.format("SchemaDatasetFacet", "SchemaDatasetFacet"),
                                "fields": [{"name": n, "type": t} for n, t in fields]}
        if assertions:
            facets["dataQualityAssertions"] = {
                "_producer": PRODUCER,
                "_schemaURL": FACET_URL.format("DataQualityAssertionsDatasetFacet", "DataQualityAssertionsDatasetFacet"),
                "assertions": assertions}
        if facets:
            d["facets"] = facets
        if rows is not None:
            d["outputFacets"] = {"outputStatistics": {
                "_producer": PRODUCER, "_schemaURL": FACET_URL.format("OutputStatisticsOutputDatasetFacet", "OutputStatisticsOutputDatasetFacet"),
                "rowCount": rows}}
        return d

    def emit(self, etype: str, job: str, run_id: str, inputs=(), outputs=(), message: str | None = None,
             job_ns: str | None = None) -> None:
        if not self.enabled:
            return
        ev = {"eventType": etype, "eventTime": self.clock(), "producer": PRODUCER, "schemaURL": SCHEMA_URL,
              "run": {"runId": run_id}, "job": {"namespace": job_ns or self.job_ns, "name": job},
              "inputs": list(inputs), "outputs": list(outputs)}
        if self.nominal:
            ev["run"]["facets"] = {"nominalTime": {
                "_producer": PRODUCER, "_schemaURL": FACET_URL.format("NominalTimeRunFacet", "NominalTimeRunFacet"),
                "nominalStartTime": f"{self.nominal}T00:00:00Z"}}
        if message:
            ev["run"].setdefault("facets", {})["errorMessage"] = {
                "_producer": PRODUCER, "_schemaURL": FACET_URL.format("ErrorMessageRunFacet", "ErrorMessageRunFacet"),
                "message": message, "programmingLanguage": "SQL"}
        append_jsonl(self.path, ev)


def load_pipeline(labdir: Path) -> tuple[dict, list[dict], list[dict]]:
    cfg = read_yaml(labdir / "pipeline.yml")
    assets = cfg["assets"]
    rfile = labdir / cfg.get("rules", "rules.yml")
    rules = (read_yaml(rfile) or {}).get("rules") or [] if rfile.exists() else []
    return cfg, assets, rules


def asset_inputs(labdir: Path, a: dict, rules_of: list[dict]) -> tuple[list[str], list[str]]:
    """(data inputs read by the asset's SQL, extra tables its rules read)."""
    if a.get("load"):
        extra = set()
        for r in rules_of:
            extra |= R.refs(r.get("invalid_when", "") + " " + r.get("query", ""))
        return [], sorted(extra - {a["name"]})
    sql = (labdir / a["sql"]).read_text(encoding="utf-8")
    ins = sorted(R.refs(sql) - {a["name"]})
    extra = set()
    for r in rules_of:
        extra |= R.refs(r.get("invalid_when", "") + " " + r.get("query", ""))
    return ins, sorted(extra - set(ins) - {a["name"]})


def wap_name(name: str) -> str:
    return "wap." + name.replace(".", "__")


def q_name(name: str) -> str:
    return "quarantine." + name.replace(".", "__")


def run(labdir: Path, as_of: str | None = None, quiet: bool = False, clock=None, run_label: str | None = None) -> dict:
    """Run the pipeline once. Returns a summary; writes runs/run-NNN.log."""
    import dagster as dg

    warnings.filterwarnings("ignore")
    logging.getLogger("dagster").setLevel(logging.CRITICAL)
    cfg, assets, rules = load_pipeline(labdir)
    as_of = as_of or str(cfg.get("as_of"))
    probs = [p for r in rules for p in R.problems(r)]
    names = {a["name"] for a in assets}
    probs += [f"{r.get('id')}: asset {r.get('asset')!r} is not in pipeline.yml" for r in rules if r.get("asset") not in names]
    if probs:
        raise SystemExit("rules.yml has problems:\n  " + "\n  ".join(probs))
    lin = Lineage(labdir, cfg, clock)
    lin.nominal = as_of
    db = labdir / "warehouse.duckdb"
    con = duckdb.connect(str(db))
    (labdir / ".tmp").mkdir(exist_ok=True)
    con.execute(f"SET temp_directory = '{(labdir / '.tmp').as_posix()}'")
    for s in SCHEMAS:
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {s}")
    rules_by_asset: dict[str, list[dict]] = {}
    for r in rules:
        rules_by_asset.setdefault(r["asset"], []).append(r)
    state: dict[str, dict] = {a["name"]: {"status": "not run", "results": [], "rows": None} for a in assets}
    run_ids = {a["name"]: str(uuid.uuid4()) for a in assets}
    dagster_assets, checks = [], []

    def key(name: str, wap: bool = False) -> "dg.AssetKey":
        parts = name.split(".")
        return dg.AssetKey(["wap", *parts] if wap else parts)

    def make(a: dict):
        name = a["name"]
        rs = rules_by_asset.get(name, [])
        ins, extra = asset_inputs(labdir, a, rs)
        bcol = a.get("batch_column")
        cls = a.get("classification", "restricted")
        deps = [key(i) for i in sorted(set(ins) | set(extra)) if i in names]

        @dg.asset(key=key(name, wap=True), deps=deps, group_name="build")
        def build():
            st = state[name]
            src = [lin.ds(i) for i in ins] if not a.get("load") else [lin.ds(Path(a["load"]).name)]
            lin.emit("START", name, run_ids[name], inputs=src)
            try:
                if a.get("load"):
                    path = (labdir / a["load"]).as_posix()
                    filt = f" WHERE {bcol} <= '{as_of}'" if bcol else ""
                    con.execute(f"CREATE OR REPLACE TABLE {wap_name(name)} AS SELECT * FROM "
                                f"read_csv('{path}', header=true, all_varchar=true){filt}")
                else:
                    sql = (labdir / a["sql"]).read_text(encoding="utf-8").replace("{as_of}", as_of)
                    con.execute(f"CREATE OR REPLACE TABLE {wap_name(name)} AS {sql}")
                st["rows_built"] = con.execute(f"SELECT COUNT(*) FROM {wap_name(name)}").fetchone()[0]
                for r in rs:
                    res = R.measure(con, r, wap_name(name), bcol, as_of)
                    if r.get("action") == "quarantine" and res.get("failing"):
                        res["quarantined"] = R.quarantine(con, r, wap_name(name), q_name(name), bcol, as_of,
                                                          run_ids[name], cls)
                    st["results"].append(res)
                st["status"] = "built"
            except Exception as e:  # a broken model fails its asset, as an orchestrator does
                st["status"] = "failed"
                st["error"] = str(e).splitlines()[0][:200]
                lin.emit("FAIL", name, run_ids[name], inputs=src, message=st["error"])
                raise

        dagster_assets.append(build)
        def make_check(r: dict):
            def check_fn():
                res = next(x for x in state[name]["results"] if x["id"] == r["id"])
                sev = dg.AssetCheckSeverity.ERROR if r["severity"] == "block" else dg.AssetCheckSeverity.WARN
                if not res["passed"] and r["severity"] == "block" and state[name]["status"] != "blocked":
                    state[name]["status"] = "blocked"
                    lin.emit("FAIL", name, run_ids[name], inputs=[lin.ds(i) for i in ins],
                             message=f"publication blocked by rule {r['id']}")
                return dg.AssetCheckResult(passed=bool(res["passed"]), severity=sev,
                                           metadata={"value": float(res["value"])})

            return dg.asset_check(asset=key(name, wap=True), name=f"rule_{r['id'].replace('-', '_')}",
                                  blocking=(r["severity"] == "block"))(check_fn)

        for r in rs:
            checks.append(make_check(r))

        @dg.asset(key=key(name), deps=[key(name, wap=True)], group_name="publish")
        def publish():
            st = state[name]
            con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM {wap_name(name)}")
            con.execute(f"COMMENT ON TABLE {name} IS 'classification: {cls}'")
            fields = [(c[0], c[1]) for c in con.execute(f"DESCRIBE {name}").fetchall()]
            st["rows"] = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            st["status"] = "published"
            assertions = [{"assertion": x["id"], "success": bool(x["passed"])} for x in st["results"]]
            src = [lin.ds(i) for i in ins] if not a.get("load") else [lin.ds(Path(a["load"]).name)]
            lin.emit("COMPLETE", name, run_ids[name], inputs=src,
                     outputs=[lin.ds(name, fields, st["rows"], assertions)])

        dagster_assets.append(publish)

    for a in assets:
        make(a)
    t0 = time.time()
    result = dg.materialize(dagster_assets + checks, raise_on_error=False,
                            run_config={"loggers": {"console": {"config": {"log_level": "CRITICAL"}}}})
    secs = time.time() - t0
    import os
    if os.environ.get("DQ_DEBUG"):
        for ev in result.all_events:
            if ev.is_failure:
                print("DEBUG", ev.step_key, ev.event_specific_data.error.cause.message[:400] if ev.event_specific_data.error.cause else ev.event_specific_data.error.message[:300] if ev.event_specific_data and hasattr(ev.event_specific_data, "error") and ev.event_specific_data.error else "")
    for a in assets:
        st = state[a["name"]]
        if st["status"] == "not run":
            st["status"] = "skipped"
        elif st["status"] == "built":
            st["status"] = "not published"
    con.close()
    runs = labdir / "runs"
    runs.mkdir(exist_ok=True)
    n = len(list(runs.glob("run-*.log"))) + 1
    lines = [f"run {n:03d}{' ' + run_label if run_label else ''} | as of {as_of} | {len(assets)} assets | "
             f"{len(rules)} rules | orchestrator success: {result.success}"]
    for a in assets:
        st = state[a["name"]]
        rows = st.get("rows") if st.get("rows") is not None else st.get("rows_built")
        extra = f" ({st['error']})" if st.get("error") else ""
        lines.append(f"  {a['name']:<26} {st['status']:<14} {'' if rows is None else str(rows) + ' rows'}{extra}")
        for res in st["results"]:
            lines.append("      " + R.describe(res))
    warned = [x["id"] for a in assets for x in state[a["name"]]["results"] if not x["passed"] and x["severity"] == "warn"]
    blocked = [x["id"] for a in assets for x in state[a["name"]]["results"] if not x["passed"] and x["severity"] == "block"]
    quarantined = sum(x.get("quarantined", 0) for a in assets for x in state[a["name"]]["results"])
    lines.append(f"warned: {', '.join(warned) or 'none'} | blocked: {', '.join(blocked) or 'none'} | "
                 f"rows quarantined: {quarantined}")
    text = "\n".join(lines) + "\n"
    write_text(runs / f"run-{n:03d}.log", text)
    import json

    def short(x):  # six decimals: no long digit runs in a file a participant may commit
        if isinstance(x, float):
            return round(x, 6)
        if isinstance(x, dict):
            return {k: short(v) for k, v in x.items()}
        if isinstance(x, list):
            return [short(v) for v in x]
        return x
    write_text(runs / "latest.json", json.dumps(short({"run": n, "as_of": as_of, "warned": warned, "blocked": blocked,
                                                    "quarantined": quarantined,
                                                    "assets": {k: {"status": v["status"], "results": v["results"]} for k, v in state.items()}}),
                                             indent=1, default=str))
    if not quiet:
        print(text, end="")
        print(f"log: {rel(runs / f'run-{n:03d}.log', labdir)} | took about {secs:.0f} s (machine-dependent)")
    return {"run": n, "as_of": as_of, "state": state, "warned": warned, "blocked": blocked,
            "quarantined": quarantined, "success": result.success}
