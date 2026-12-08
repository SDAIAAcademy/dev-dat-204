"""The lab kit's working commands. Run from the labs folder of the course:

    uv run kit/dq.py run 2.1                    run the pipeline of lab 2.1 (--as-of 2026-03-27)
    uv run kit/dq.py sql 1.2 profile.sql        run the queries of a file (or a quoted query)
    uv run kit/dq.py profile 1.2 raw.claims     a column profile of one table
    uv run kit/dq.py results 1.3                the rule results of the latest run
    uv run kit/dq.py pandera 1.3                run pandera_checks.py on stg.claims
    uv run kit/dq.py score 1.4                  scorecard.md from the rules, by batch day
    uv run kit/dq.py anomalies 2.2              backtest volume and distribution rules over the days
    uv run kit/dq.py contract 2.3 validate      validate | test | diff OLD NEW
    uv run kit/dq.py ci 2.4 --ref change-a      the local CI runner on one branch
    uv run kit/dq.py lineage 3.3 --downstream raw.claim_lines   (--upstream X, --check, --events)
    uv run kit/dq.py consume 3.1 fraud_scoring_job               a consumer job reads its tables
    uv run kit/dq.py alerts 3.2                 apply alerts.yml to the 28-day replay
    uv run kit/dq.py drill 3.4 start            start | next | status of the timed drill
    uv run kit/dq.py inject capstone FILE.yml   change raw files as a scenario describes (assessor)

Lab folders live in the workspace (see lab.py). Nothing here prints a member's or a claim's
values into a log; profiles and query results go to your terminal only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from core import contract as C  # noqa: E402
from core import lineage as L  # noqa: E402
from core import pipe, signals  # noqa: E402
from core import rules as R  # noqa: E402
from core.util import need_lab, pct, read_yaml, rel, table, write_text  # noqa: E402

MAX_ROWS = 15


def connect(labdir: Path, read_only: bool = True):
    import duckdb
    db = labdir / "warehouse.duckdb"
    if not db.exists():
        sys.exit("no warehouse yet: run the pipeline first (uv run kit/dq.py run <lab>)")
    return duckdb.connect(str(db), read_only=read_only)


def show(cur, limit: int = MAX_ROWS) -> None:
    cols = [d[0] for d in cur.description]
    rows = cur.fetchmany(limit + 1)
    print(table([list(r) for r in rows[:limit]], cols))
    if len(rows) > limit:
        print(f"(first {limit} rows shown)")


def cmd_run(a):
    d = need_lab(a.lab)
    s = pipe.run(d, as_of=a.as_of)
    if a.strict and (s["blocked"] or not s["success"]):
        sys.exit(1)


def cmd_sql(a):
    d = need_lab(a.lab)
    src = d / a.query if (d / a.query).exists() else None
    text = src.read_text(encoding="utf-8") if src else a.query
    stmts, name, code = [], None, []
    for ln in text.splitlines():  # comment lines name the next query; a semicolon in a comment is ignored
        if ln.strip().startswith("--"):
            if not "".join(code).strip():
                name = ln.strip("- ").strip()
            continue
        parts = ln.split(";")
        code.append(parts[0])
        for part in parts[1:]:
            if "".join(code).strip():
                stmts.append((name, "\n".join(code).strip()))
            name, code = None, [part]
    if "".join(code).strip():
        stmts.append((name, "\n".join(code).strip()))
    con = connect(d)
    for i, (name, s) in enumerate(stmts, 1):
        print(f"\n[{i}] {name or s.splitlines()[0][:70]}")
        try:
            cur = con.execute(s)
            if cur.description:
                show(cur)
        except Exception as e:
            print("  error:", str(e).splitlines()[0])
    con.close()


def cmd_profile(a):
    d = need_lab(a.lab)
    con = connect(d)
    cols = con.execute(f"DESCRIBE {a.table}").fetchall()
    n = con.execute(f"SELECT COUNT(*) FROM {a.table}").fetchone()[0]
    rows = []
    for c in cols:
        name = c[0]
        q = (f"SELECT COUNT(*) FILTER (WHERE {name} IS NULL OR CAST({name} AS VARCHAR) = ''), "
             f"COUNT(DISTINCT {name}), MIN({name}), MAX({name}) FROM {a.table}")
        empty, distinct, mn, mx = con.execute(q).fetchone()
        top = ""
        if distinct <= 12:
            vals = con.execute(f"SELECT CAST({name} AS VARCHAR), COUNT(*) FROM {a.table} GROUP BY 1 ORDER BY 2 DESC LIMIT 4").fetchall()
            top = "; ".join(f"{v[0]!r}:{v[1]}" for v in vals)
        rows.append([name, c[1], empty, distinct, mn, mx, top])
    print(f"{a.table}: {n} rows")
    print(table(rows, ["column", "type", "null or empty", "distinct", "min", "max", "top values (if 12 or fewer)"]))
    con.close()


def latest(d: Path) -> dict:
    p = d / "runs" / "latest.json"
    if not p.exists():
        sys.exit("no run yet: uv run kit/dq.py run <lab>")
    return json.loads(p.read_text(encoding="utf-8"))


def cmd_results(a):
    d = need_lab(a.lab)
    lt = latest(d)
    rows = []
    for asset, st in lt["assets"].items():
        for r in st["results"]:
            rows.append([r["id"], asset, r.get("dimension"), r.get("failing"), r.get("total"),
                         pct(r["value"]) if isinstance(r["value"], float) and r["value"] <= 1 else r["value"],
                         f"{r['op']} {r['threshold']}", "pass" if r["passed"] else r["severity"].upper()])
    print(f"run {lt['run']} as of {lt['as_of']}")
    print(table(rows, ["rule", "asset", "dimension", "failing", "rows", "value", "threshold", "result"]))


def cmd_pandera(a):
    d = need_lab(a.lab)
    import importlib.util
    import pandera.pandas as pa
    spec = importlib.util.spec_from_file_location("pandera_checks", d / "pandera_checks.py")
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except NotImplementedError as e:
        print(f"pandera_checks.py is not written yet: {e}")
        return
    except Exception as e:  # a typo in the participant's file: say where, without a long trace
        print(f"pandera_checks.py did not load: {type(e).__name__}: {e}")
        return
    if not hasattr(mod, "schema"):
        print("pandera_checks.py defines no 'schema' yet")
        return
    con = connect(d)
    tbl = getattr(mod, "TABLE", "stg.claims")
    df = con.execute(f"SELECT * FROM {tbl}").df()
    con.close()
    try:
        mod.schema.validate(df, lazy=True)
        print(f"{tbl}: {len(df)} rows, every check passed")
        return
    except pa.errors.SchemaErrors as e:
        fc = e.failure_cases
        rows = []
        for chk, grp in fc.groupby("check", dropna=False):
            cols = sorted({str(c) for c in grp["column"].dropna()})
            where = cols[0] if len(cols) == 1 else "(rows: compares columns)"
            rows.append([where, chk, int(grp["index"].nunique())])
        print(f"{tbl}: {len(df)} rows")
        print(table(rows, ["column", "check", "failing rows"]))


def per_day(con, rule: dict, obj: str, bcol: str, days: list[str]) -> list[dict]:
    out = []
    for day in days:
        r = dict(rule, scope="batch")
        out.append(R.measure(con, r, obj, bcol, day))
    return out


def cmd_score(a):
    d = need_lab(a.lab)
    cfg = read_yaml(d / "pipeline.yml")
    bcols = {x["name"]: x.get("batch_column") for x in cfg["assets"]}
    rules = read_yaml(d / cfg.get("rules", "rules.yml"))["rules"]
    sc = read_yaml(d / "scorecard.yml") or {}
    con = connect(d)
    days = [r[0].isoformat() for r in con.execute("SELECT DISTINCT received_date FROM stg.claims ORDER BY 1").fetchall()]
    weights = sc.get("weights") or {}
    lines = [f"# Scorecard, batch days {days[0]} to {days[-1]}", ""]
    total_w = total_s = 0.0
    rows = []
    trend = {}
    for r in rules:
        if r.get("query") or r.get("volume") or r.get("distribution"):
            continue
        bcol = bcols.get(r["asset"])
        if not bcol:
            res = R.measure(con, dict(r, scope="all"), r["asset"], None, days[-1])
            score = 1 - res["value"] if isinstance(res["value"], float) else (1.0 if res["passed"] else 0.0)
            trend[r["id"]] = None
        else:
            series = per_day(con, r, r["asset"], bcol, days)
            trend[r["id"]] = [1 - x["value"] for x in series]
            score = sum(1 - x["value"] for x in series) / len(series)
        w = float(weights.get(r["id"], weights.get(r.get("dimension"), 1)))
        total_w += w
        total_s += w * score
        rows.append([r["id"], r.get("element", ""), r.get("dimension"), f"{100 * score:.2f}", w])
    overall = total_s / total_w if total_w else 0
    lines.append(f"Overall score (weighted): **{100 * overall:.2f}**")
    lines.append("")
    lines.append("| Rule | Element | Dimension | Score | Weight |")
    lines.append("|---|---|---|---|---|")
    lines += [f"| {' | '.join(str(c) for c in row)} |" for row in rows]
    for b in sc.get("breakdowns") or []:
        r = next(x for x in rules if x["id"] == b["rule"])
        pred = r["invalid_when"]
        q = (f"SELECT {b['by']}, COUNT(*) AS n, AVG(CASE WHEN {pred} THEN 0.0 ELSE 1.0 END) AS score "
             f"FROM {r['asset']} WHERE {bcols[r['asset']]} >= DATE '{b.get('from', days[0])}' GROUP BY 1 "
             f"ORDER BY score LIMIT {int(b.get('worst', 3))}")
        lines += ["", f"Worst {b['by']} for {r['id']} from {b.get('from', days[0])}:", "",
                  f"| {b['by']} | rows | score |", "|---|---|---|"]
        lines += [f"| {x[0]} | {x[1]} | {100 * x[2]:.2f} |" for x in con.execute(q).fetchall()]
    for rid in sc.get("trend") or []:
        series = trend.get(rid)
        if series:
            lines += ["", f"Trend of {rid} by batch day (score, lowest first week vs last week): "
                      f"{100 * min(series[:7]):.2f} vs {100 * min(series[-7:]):.2f}", "",
                      "| Day | " + " | ".join(x[-2:] for x in days) + " |",
                      "|---|" + "---|" * len(days),
                      f"| {rid} | " + " | ".join(f"{100 * s:.1f}" for s in series) + " |"]
    con.close()
    write_text(d / "scorecard.md", "\n".join(lines) + "\n")
    print("\n".join(lines[:4 + len(rows) + 3]))
    print("... written to scorecard.md")


def cmd_anomalies(a):
    d = need_lab(a.lab)
    cfg = read_yaml(d / "pipeline.yml")
    bcols = {x["name"]: x.get("batch_column") for x in cfg["assets"]}
    rules = [r for r in read_yaml(d / cfg.get("rules", "rules.yml"))["rules"] if r.get("volume") or r.get("distribution")]
    con = connect(d)
    days = [r[0].isoformat() for r in con.execute("SELECT DISTINCT received_date FROM stg.claims ORDER BY 1").fetchall()]
    if a.explore:
        q = (f"SELECT received_date, strftime(received_date, '%a') AS weekday, COUNT(*) AS claims, "
             f"{', '.join(f'ROUND(AVG(CASE WHEN {a.explore} = {v!r} THEN 1.0 ELSE 0 END), 3) AS {str(v).replace('-', '_')}' for v in [x[0] for x in con.execute(f'SELECT DISTINCT {a.explore} FROM stg.claims ORDER BY 1').fetchall()][:6])} "
             f"FROM stg.claims GROUP BY 1 ORDER BY 1")
        show(con.execute(q), limit=40)
        con.close()
        return
    alarms = []
    for day in days[7:]:
        for r in rules:
            res = R.measure(con, dict(r, scope="batch"), r["asset"], bcols[r["asset"]], day)
            if not res["passed"]:
                wd = dt.date.fromisoformat(day).strftime("%a")
                alarms.append([day, wd, r["id"], f"{res['value']:.3f}", f"{res['op']} {res['threshold']}"])
    con.close()
    print(f"backtest over {len(days) - 7} batch days ({days[7]} to {days[-1]}), {len(rules)} rules")
    print(table(alarms, ["day", "weekday", "rule", "value", "threshold"]) if alarms else "no alarms")
    print(f"alarms: {len(alarms)}")


def cmd_contract(a):
    d = need_lab(a.lab)
    path = d / (a.file or "contracts/claims_feed.odcs.yaml")
    if a.action == "validate":
        probs = C.validate(C.load(str(path)))
        print("\n".join("  " + p for p in probs) or "  no problems")
        print("valid" if not probs else f"{len(probs)} problems")
        return
    if a.action == "diff":
        rules = read_yaml(d / "contracts" / "compat_rules.yml") if (d / "contracts" / "compat_rules.yml").exists() else {}
        for c in C.classify(C.diff(C.load(str(d / a.old)), C.load(str(d / a.new))), rules):
            print(f"{c[0]:<10} {c[1]:<24} {c[2]}")
        return
    # test: the contract against the data in the warehouse
    c = C.load(str(path))
    as_of = read_yaml(d / "pipeline.yml").get("as_of")
    con = connect(d)
    out = []
    for obj in c.get("schema") or []:
        tbl = obj.get("physicalName") or obj["name"]
        have = {r[0] for r in con.execute(f"DESCRIBE {tbl}").fetchall()}
        n = con.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        for p in obj.get("properties") or []:
            col = p.get("physicalName") or p["name"]
            if col not in have:
                out.append(("FAIL", f"{tbl}.{col}: column missing"))
                continue
            if p.get("required"):
                k = con.execute(f"SELECT COUNT(*) FROM {tbl} WHERE {col} IS NULL OR CAST({col} AS VARCHAR) = ''").fetchone()[0]
                out.append(("PASS" if k == 0 else "FAIL", f"{tbl}.{col} required: {k} empty of {n}"))
            if p.get("unique"):
                k = con.execute(f"SELECT COUNT(*) - COUNT(DISTINCT {col}) FROM {tbl}").fetchone()[0]
                out.append(("PASS" if k == 0 else "FAIL", f"{tbl}.{col} unique: {k} repeated"))
            for q in p.get("quality") or []:
                out.append(quality(con, q, tbl, col, n))
        for q in obj.get("quality") or []:
            out.append(quality(con, q, tbl, None, n))
    for s in c.get("slaProperties") or []:
        key = C.sla_key(s)
        if key in ("latency", "frequency") and s.get("element"):
            tbl, col = s["element"].rsplit(".", 1)
            tbl = next((o.get("physicalName") or o["name"] for o in c.get("schema") or [] if o["name"] == tbl), tbl)
            newest = con.execute(f"SELECT MAX(CAST({col} AS DATE)) FROM {tbl}").fetchone()[0]
            age = (dt.date.fromisoformat(str(as_of)) - newest).days
            limit = float(s["value"]) * (1 / 24 if str(s.get("unit", "d")).startswith("h") else 1)
            if key == "latency":
                out.append(("PASS" if age <= limit else "FAIL",
                            f"latency on {s['element']}: newest batch {age} day(s) before {as_of}, limit {s['value']} {s.get('unit', 'd')}"))
        else:
            out.append(("INFO", f"{s.get('property')} {s.get('value')} {s.get('unit', '')}: recorded, not measured here"))
    con.close()
    for st, msg in out:
        print(f"  {st:<5} {msg}")
    fails = sum(1 for st, _ in out if st == "FAIL")
    print(f"contract test: {fails} failed of {sum(1 for st, _ in out if st != 'INFO')}")


def quality(con, q: dict, tbl: str, col: str | None, n: int):
    metric = q.get("metric") or q.get("rule")
    if q.get("type") == "sql":
        v = con.execute(q["query"].replace("{object}", tbl).replace("{property}", col or "")).fetchone()[0]
        label = q.get("description") or "sql rule"
    elif metric == "nullValues":
        v = con.execute(f"SELECT COUNT(*) FROM {tbl} WHERE {col} IS NULL OR CAST({col} AS VARCHAR) = ''").fetchone()[0]
        label = f"{tbl}.{col} nullValues"
    elif metric == "duplicateValues":
        v = con.execute(f"SELECT COUNT(*) - COUNT(DISTINCT {col}) FROM {tbl}").fetchone()[0]
        label = f"{tbl}.{col} duplicateValues"
    elif metric == "rowCount":
        v, label = n, f"{tbl} rowCount"
    else:
        return ("INFO", f"{metric}: not measured by this kit")
    if q.get("unit") == "percent" and metric != "rowCount":
        v = 100.0 * v / n if n else 0.0
    op = next((k for k in R.OPS if k in q), None)
    ok = R.OPS[op](v, q[op]) if op else True
    return ("PASS" if ok else "FAIL", f"{label}: {v:g} {op} {q.get(op)}")


def cmd_ci(a):
    from core import cilocal
    d = need_lab(a.lab)
    sys.exit(cilocal.run(d, a.ref, d / "ci-logs"))


def cmd_lineage(a):
    d = need_lab(a.lab)
    cfg = read_yaml(d / "pipeline.yml")
    path = d / (cfg.get("lineage") or {}).get("path", "runs/events.jsonl")
    ev = L.load(path)
    if not ev:
        sys.exit(f"no events in {rel(path, d)}: is lineage enabled in pipeline.yml, and did a run follow?")
    if a.events:
        print(L.runs(ev, a.job))
    elif a.check:
        gaps = L.check(ev)
        print("\n".join(gaps) if gaps else "no gaps: every dataset read is produced by a job in the events")
        jobs = sorted({f"{e['job']['namespace']}/{e['job']['name']}" for e in ev})
        print(f"{len(ev)} events, {len(jobs)} jobs")
    else:
        start = L.resolve(a.downstream or a.upstream, ev)
        dss, jobs = (L.downstream if a.downstream else L.upstream)(start, ev)
        print(f"{'downstream' if a.downstream else 'upstream'} of {start}")
        print("datasets:\n  " + ("\n  ".join(dss) or "(none)"))
        print("jobs:\n  " + ("\n  ".join(jobs) or "(none)"))


def cmd_consume(a):
    d = need_lab(a.lab)
    for line in L.consume(d, a.consumer):
        print(f"  {a.consumer} read {line}")


def cmd_alerts(a):
    d = need_lab(a.lab)
    cfg = read_yaml(d / "alerts.yml")
    res = signals.evaluate(d, cfg)
    rows = [[p["day"].isoformat(), p["dataset"], p["signal"], p["why"], p["to"]] for p in res["pages"]]
    print(table(rows, ["day", "dataset", "signal", "why", "paged"]) if rows else "no pages")
    by = {}
    for p in res["pages"]:
        by[p["to"]] = by.get(p["to"], 0) + 1
    print(f"pages: {len(res['pages'])} (" + ", ".join(f"{k}: {v}" for k, v in sorted(by.items())) + ")")
    inc = read_yaml(d / "incidents.yml") if (d / "incidents.yml").exists() else None
    if inc:
        hit = 0
        for i in inc["incidents"]:
            ok = any(p["day"].isoformat() == i["day"] and p["signal"] == i["signal"] and p["to"] == i["owner"]
                     for p in res["pages"])
            hit += ok
            print(f"  {'paged' if ok else 'MISSED':<6} {i['what']} (to {i['owner']})")
        print(f"real incidents paged to their owner: {hit} of {len(inc['incidents'])}")


def cmd_drill(a):
    d = need_lab(a.lab)
    sc = read_yaml(d / "drill" / "scenario.yml")
    st_path = d / "drill" / ".state.json"
    if a.action == "start":
        write_text(st_path, json.dumps({"started": time.time(), "shown": 0}))
        print(sc["briefing"].strip())
        a.action = "next"
    if not st_path.exists():
        sys.exit("the drill has not started: uv run kit/dq.py drill 3.4 start")
    st = json.loads(st_path.read_text(encoding="utf-8"))
    elapsed = (time.time() - st["started"]) / 60
    if a.fast:
        elapsed = 10 ** 6
    injects = sc["injects"]
    due = [i for i in injects if i["at"] <= elapsed]
    if a.action == "status":
        print(f"T+{int(elapsed)} min; {len(due)} of {len(injects)} injects released")
        return
    for i in due[st["shown"]:]:
        print(f"\n--- T+{i['at']} min · {i['from']} ---\n{i['text'].strip()}")
    st["shown"] = len(due)
    write_text(st_path, json.dumps(st))
    nxt = next((i for i in injects if i["at"] > elapsed), None)
    print(f"\n(T+{int(min(elapsed, 999))} min. " + (f"Next inject at T+{nxt['at']} min: run 'drill 3.4 next' then.)" if nxt else "No more injects.)"))


def cmd_inject(a):
    d = need_lab(a.lab)
    import duckdb
    sc = read_yaml(Path(a.scenario))
    con = duckdb.connect()
    for st in sc["statements"]:
        f = d / "data" / "raw" / f"{st['table']}.csv"
        con.execute(f"CREATE OR REPLACE TABLE t AS SELECT * FROM read_csv('{f.as_posix()}', header=true, all_varchar=true)")
        con.execute(st["sql"])
        con.execute(f"COPY t TO '{f.as_posix()}' (HEADER, DELIMITER ',')")
    con.close()
    print(f"scenario applied: {sc.get('title', 'untitled')} ({len(sc['statements'])} changes); the files changed, "
          "the pipeline has not run yet")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("run"); s.add_argument("lab"); s.add_argument("--as-of"); s.add_argument("--strict", action="store_true"); s.set_defaults(f=cmd_run)
    s = sp.add_parser("sql"); s.add_argument("lab"); s.add_argument("query"); s.set_defaults(f=cmd_sql)
    s = sp.add_parser("profile"); s.add_argument("lab"); s.add_argument("table"); s.set_defaults(f=cmd_profile)
    s = sp.add_parser("results"); s.add_argument("lab"); s.set_defaults(f=cmd_results)
    s = sp.add_parser("pandera"); s.add_argument("lab"); s.set_defaults(f=cmd_pandera)
    s = sp.add_parser("score"); s.add_argument("lab"); s.set_defaults(f=cmd_score)
    s = sp.add_parser("anomalies"); s.add_argument("lab"); s.add_argument("--explore"); s.set_defaults(f=cmd_anomalies)
    s = sp.add_parser("contract"); s.add_argument("lab"); s.add_argument("action", choices=["validate", "test", "diff"])
    s.add_argument("old", nargs="?"); s.add_argument("new", nargs="?"); s.add_argument("--file"); s.set_defaults(f=cmd_contract)
    s = sp.add_parser("ci"); s.add_argument("lab"); s.add_argument("--ref", default="main"); s.set_defaults(f=cmd_ci)
    s = sp.add_parser("lineage"); s.add_argument("lab"); g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--downstream"); g.add_argument("--upstream"); g.add_argument("--check", action="store_true")
    g.add_argument("--events", action="store_true"); s.add_argument("--job"); s.set_defaults(f=cmd_lineage)
    s = sp.add_parser("consume"); s.add_argument("lab"); s.add_argument("consumer"); s.set_defaults(f=cmd_consume)
    s = sp.add_parser("alerts"); s.add_argument("lab"); s.set_defaults(f=cmd_alerts)
    s = sp.add_parser("drill"); s.add_argument("lab"); s.add_argument("action", choices=["start", "next", "status"])
    s.add_argument("--fast", action="store_true", help=argparse.SUPPRESS); s.set_defaults(f=cmd_drill)
    s = sp.add_parser("inject"); s.add_argument("lab"); s.add_argument("scenario"); s.set_defaults(f=cmd_inject)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
