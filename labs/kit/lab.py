"""Start and check the labs. Run from the labs folder of the course:

    uv run kit/lab.py list                       the labs, and which ones you started
    uv run kit/lab.py start 2.1                  a fresh lab folder in the workspace
    uv run kit/lab.py start 2.1 --variant K7Q2   the cohort's variant data, if the trainer gives one
    uv run kit/lab.py start 2.1 --discard        throw your 2.1 folder away and start again
    uv run kit/lab.py start capstone --data DIR  the capstone with the files your trainer gave the cohort
    uv run kit/lab.py check 2.1                  is the evidence of the lab there?

The workspace is the folder labs/work of the course (git ignores it); set DAT204_WS to put it
elsewhere. Every lab starts from a supplied state: the course's base pipeline, data made by the
generator, and the reference work of the earlier labs it needs (from solutions/). No lab needs
your own result of another lab. The capstone starts from the data files in start/capstone, or from
the folder given with --data.

A check of a graded lab (1.2, 2.1, 2.4, 3.3, 3.4) looks at the form of the evidence only: that it
is there, complete and safe. It never says whether your answer is right; the trainer marks that.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from core import gen, lineage as L, pipe, signals  # noqa: E402
from core.util import GRADED, KIT, LAB_IDS, LABS, lab_dir, read_jsonl, read_yaml, rel, write_text, write_yaml, workspace  # noqa: E402

SOL = LABS / "solutions"
START = KIT / "start"
DATES = "2026-03-01T09:00:00+03:00"
KIT_AUTHOR = ("Course Kit", "course-kit@example.invalid")
CAPSTONE_FILES = ("members.csv", "providers.csv", "requests.csv", "decisions.csv")


def _rm(path: Path) -> None:
    def onerror(func, p, _):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        shutil.rmtree(path, onerror=onerror)


def overlay(src: Path, dst: Path) -> None:
    if src.exists():
        shutil.copytree(src, dst, dirs_exist_ok=True)


def base(d: Path, variant: str, plants=gen.ALL_PLANTS, extra=(), last_day=gen.DAYS) -> dict:
    overlay(START / "base", d)
    return gen.claims_platform(d / "data" / "raw", variant, plants, extra, last_day)


def quiet_run(d: Path, as_of=None) -> dict:
    return pipe.run(d, as_of=as_of, quiet=True)


def set_yaml(path: Path, fn) -> None:
    data = read_yaml(path)
    fn(data)
    write_yaml(path, data)


def gitc(repo: Path, *args: str, author=KIT_AUTHOR, date=DATES) -> None:
    env = dict(os.environ, GIT_AUTHOR_NAME=author[0], GIT_AUTHOR_EMAIL=author[1], GIT_COMMITTER_NAME=author[0],
               GIT_COMMITTER_EMAIL=author[1], GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    subprocess.run(["git", "-C", str(repo), "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", *args],
                   check=True, env=env, capture_output=True)


# ----------------------------------------------------------------------------- starts

def start_lab(lab: str, d: Path, variant: str, data: Path | None = None) -> str:
    """Make the lab folder d. Returns one line on what is in it."""
    if lab == "1.1":
        overlay(START / "1.1", d)
        return "defects.md (eight described defects) and mapping.md (to fill)"
    if lab == "1.2":
        base(d, variant, plants=gen.plants_for(variant))
        overlay(START / "1.2", d)
        quiet_run(d)
        return "raw and staging tables loaded, no rules; profile.sql and proposals.md to fill"
    if lab == "1.3":
        base(d, variant)
        overlay(START / "1.3", d)
        quiet_run(d)
        return "the pipeline with two example rules in rules.yml; pandera_checks.py to fill"
    if lab == "1.4":
        base(d, variant)
        shutil.copy(SOL / "1.3" / "rules.yml", d / "rules.yml")
        overlay(START / "1.4", d)
        quiet_run(d)
        return "the reference rules of lab 1.3, run once; scorecard.yml to edit"
    if lab == "2.1":
        base(d, variant, extra=("G1",))
        shutil.copy(SOL / "1.3" / "rules.yml", d / "rules.yml")
        overlay(START / "2.1", d)
        quiet_run(d, as_of="2026-03-27")
        return "yesterday's run published (as of 2026-03-27); today's batch (2026-03-28) has arrived; rules.yml all warnings"
    if lab == "2.2":
        base(d, variant, extra=("V1", "V2"))
        overlay(START / "2.2", d)
        quiet_run(d)
        return "28 batch days loaded; rules.yml holds a first volume rule and a first distribution rule"
    if lab == "2.3":
        base(d, variant, last_day=26)
        shutil.copy(SOL / "2.1" / "rules.yml", d / "rules.yml")
        overlay(START / "2.3", d)
        quiet_run(d)
        return "contracts/claims_feed.odcs.yaml version 1.0.0; the warehouse as of 2026-03-28"
    if lab == "2.4":
        return start_24(d, variant)
    if lab == "3.1":
        base(d, variant)
        shutil.copy(SOL / "2.1" / "rules.yml", d / "rules.yml")
        overlay(START / "3.1", d)
        quiet_run(d)
        return "the pipeline with lineage switched off and three consumer jobs to instrument"
    if lab == "3.2":
        overlay(START / "3.2", d)
        signals.replay(d, variant)
        return "runs/replay.jsonl (28 days of run events) and alerts.yml as the team left it"
    if lab == "3.3":
        return start_33(d, variant)
    if lab == "3.4":
        return start_34(d, variant)
    if lab == "capstone":
        return start_capstone(d, data)
    raise SystemExit(f"no start for {lab}")


def variant_24(variant: str) -> dict:
    """What the producer's two branches change, by variant (A0 is the version the solutions show)."""
    k = gen.seed_of(variant, "contract")
    return {"new_property": ["referral_id", "episode_ref", "facility_ref", "batch_ref"][k % 4],
            "latency_h": [12, 16, 18, 20][(k // 4) % 4],
            "retyped": [["amount_allowed", "amount_billed"], ["amount_billed"], ["amount_allowed"]][(k // 16) % 3],
            "required": "dx_code"}


def start_24(d: Path, variant: str = "A0") -> str:
    d.mkdir(parents=True)
    overlay(START / "2.4", d)
    (d / "gitignore").rename(d / ".gitignore")
    (d / "ci").mkdir(exist_ok=True)
    shutil.copy(KIT / "core" / "contract.py", d / "ci" / "contract_check.py")
    contract_path = d / "contracts" / "claims_feed.odcs.yaml"
    head = "".join(ln for ln in (SOL / "2.3" / "contracts" / "claims_feed.odcs.yaml").read_text(encoding="utf-8")
                   .splitlines(keepends=True) if ln.startswith("#"))
    write_contract = lambda c: write_text(contract_path, head + yaml.safe_dump(c, sort_keys=False, allow_unicode=True))
    write_contract(read_yaml(SOL / "2.3" / "contracts" / "claims_feed.odcs.yaml"))
    branches = d / "_branches"
    plans = {name: read_yaml(branches / f"{name}.yml") for name in ("change-a", "change-b")}
    v = variant_24(variant)
    for ch in plans["change-a"]["changes"]:
        if ch["op"] == "add_property":
            ch["property"]["name"] = v["new_property"]
        if ch["op"] == "set_sla":
            ch["values"]["value"] = v["latency_h"]
    plans["change-a"]["message"] = plans["change-a"]["message"].format(**v)
    plans["change-b"]["changes"] = ([{"op": "set", "object": "claims", "property": p, "values": {"logicalType": "string"}}
                                     for p in v["retyped"]]
                                    + [{"op": "set", "object": "claims", "property": v["required"], "values": {"required": True}},
                                       {"op": "version", "value": "1.2.0"}])
    _rm(branches)
    subprocess.run(["git", "init", "-q", "-b", "main", str(d)], check=True)
    gitc(d, "add", "-A")
    gitc(d, "commit", "-q", "-m", "Contract for the claims feed, version 1.1.0, and the contract workflow")
    producer = ("Claims Intake Team", "claims-intake@example.invalid")
    for name, plan in plans.items():
        gitc(d, "switch", "-q", "-c", name, "main")
        path = d / "contracts" / "claims_feed.odcs.yaml"
        c = read_yaml(path)
        apply_change(c, plan["changes"])
        write_contract(c)
        gitc(d, "commit", "-q", "-am", plan["message"], author=producer, date="2026-03-02T10:00:00+03:00")
        gitc(d, "switch", "-q", "main")
    return "a git repository: main (contract 1.1.0, workflow, compat_rules.yml) and branches change-a and change-b"


def apply_change(c: dict, changes: list[dict]) -> None:
    for ch in changes:
        obj = next(o for o in c["schema"] if o["name"] == ch.get("object", "claims"))
        if ch["op"] == "add_property":
            obj["properties"].append(ch["property"])
        elif ch["op"] == "set":
            p = next(p for p in obj["properties"] if p["name"] == ch["property"])
            p.update(ch["values"])
        elif ch["op"] == "set_sla":
            s = next(s for s in c["slaProperties"] if s["property"] == ch["property"])
            s.update(ch["values"])
        elif ch["op"] == "version":
            c["version"] = ch["value"]


def lineage_ready(d: Path) -> None:
    def fix(p):
        p["lineage"]["enabled"] = True
    set_yaml(d / "pipeline.yml", fix)


def start_33(d: Path, variant: str) -> str:
    info = base(d, variant, extra=("L1",))
    shutil.copy(SOL / "2.1" / "rules.yml", d / "rules.yml")
    lineage_ready(d)
    overlay(START / "3.3", d)
    quiet_run(d, as_of="2026-03-27")
    for c in ("actuarial_monthly_pack", "provider_payment_run", "fraud_scoring_job"):
        L.consume(d, c)
    quiet_run(d, as_of="2026-03-28")
    # which consumers have read since the defective run depends on the variant
    order = ["actuarial_monthly_pack", "provider_payment_run", "fraud_scoring_job"]
    k = gen.seed_of(variant, "consumers") % 3
    for c in (order[k], order[(k + 1) % 3]):
        L.consume(d, c)
    msg = (d / "incident.md").read_text(encoding="utf-8").replace("{provider}", info["unit_error_provider"])
    write_text(d / "incident.md", msg)
    return "two runs with lineage events (2026-03-27 and 2026-03-28), consumers' events, incident.md and impact.md"


def start_34(d: Path, variant: str) -> str:
    info = base(d, variant, extra=("X1",))
    shutil.copy(SOL / "2.1" / "rules.yml", d / "rules.yml")
    lineage_ready(d)
    overlay(START / "3.4", d)
    quiet_run(d, as_of="2026-03-27")
    for c in ("actuarial_monthly_pack", "provider_payment_run", "fraud_scoring_job"):
        L.consume(d, c)
    quiet_run(d, as_of="2026-03-28")
    L.consume(d, "fraud_scoring_job")
    sc = d / "drill" / "scenario.yml"
    sc.write_text(sc.read_text(encoding="utf-8").replace("{providers}", ", ".join(info["resend_providers"])),
                  encoding="utf-8")
    return "today's run done (as of 2026-03-28) with one warning; the payment run is due; drill/ holds the scenario"


def start_capstone(d: Path, data: Path | None) -> str:
    """The provided pipeline as a git repository, with the provided data files or the cohort's own."""
    d.mkdir(parents=True)
    overlay(START / "capstone", d)
    (d / "gitignore").rename(d / ".gitignore")
    if data is not None:
        for name in CAPSTONE_FILES:
            shutil.copy(data / name, d / "data" / "raw" / name)
    (d / "ci").mkdir(exist_ok=True)
    shutil.copy(KIT / "core" / "contract.py", d / "ci" / "contract_check.py")
    rows = {}
    for name in CAPSTONE_FILES:
        with open(d / "data" / "raw" / name, encoding="utf-8") as f:
            rows[name] = sum(1 for _ in f) - 1
    subprocess.run(["git", "init", "-q", "-b", "main", str(d)], check=True)
    gitc(d, "add", "-A")
    gitc(d, "commit", "-q", "-m", "The prior-approval pipeline as provided")
    quiet_run(d)
    return (f"the prior-approval pipeline ({rows['requests.csv']} requests, {rows['decisions.csv']} decisions), "
            "a git repository")


# ----------------------------------------------------------------------------- checks

def table_rows(md: str) -> list[list[str]]:
    rows = []
    for line in md.splitlines():
        if line.strip().startswith("|") and not re.match(r"^\s*\|[\s:|-]+\|\s*$", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows[1:] if rows else []


ID_PATTERN = re.compile(r"\b(MB|CL)-\d{4,}\b")


def check_lab(lab: str, d: Path) -> list[tuple[bool, str]]:
    out: list[tuple[bool, str]] = []
    ok = lambda cond, msg: out.append((bool(cond), msg))
    if lab == "1.1":
        rows = [r for r in table_rows((d / "mapping.md").read_text(encoding="utf-8")) if len(r) >= 5]
        filled = [r for r in rows if all(r[1:5])]
        ok(len(filled) == 8, f"mapping.md: {len(filled)} of 8 defects with dimension, check, where and severity")
        ref = SOL / "1.1" / "mapping.md"
        if ref.exists() and filled:
            refrows = {r[0]: r for r in table_rows(ref.read_text(encoding="utf-8"))}
            same = sum(1 for r in filled if r[0] in refrows and r[1].lower() == refrows[r[0]][1].lower())
            out.append((True, f"dimension matches the reference on {same} of 8 (formative; discuss the others)"))
    elif lab == "1.2":
        sql = re.sub(r"--.*", "", (d / "profile.sql").read_text(encoding="utf-8"))
        n = len([s for s in sql.split(";") if re.search(r"\bselect\b", s, re.I)])
        ok(n >= 6, f"profile.sql: {n} queries (at least 6: column, relationship and dependency profiles)")
        kinds = {k: bool(re.search(p, sql, re.I)) for k, p in
                 {"relationship (a join or NOT IN across tables)": r"(join|not\s+in|not\s+exists)",
                  "dependency (grouping by one column, counting another)": r"group\s+by"}.items()}
        for k, v in kinds.items():
            ok(v, f"profile.sql has a {k} query")
        rows = [r for r in table_rows((d / "proposals.md").read_text(encoding="utf-8")) if len(r) >= 5]
        full = [r for r in rows if all(r[:5])]
        ok(len(full) >= 8, f"proposals.md: {len(full)} rules with element, dimension, threshold, defect and evidence (8 or more)")
        ok(not ID_PATTERN.search((d / "proposals.md").read_text(encoding="utf-8")),
           "proposals.md carries no member or claim identifier")
    elif lab == "1.3":
        lt = latest(d)
        rules = (read_yaml(d / "rules.yml") or {}).get("rules") or []
        ok(len(rules) >= 8, f"rules.yml: {len(rules)} rules (8 or more)")
        ok(all(r.get("owner") and r.get("element") and r.get("dimension") for r in rules), "every rule has an element, a dimension and an owner")
        ran = sum(len(a["results"]) for a in lt["assets"].values())
        ok(ran == len(rules), f"the latest run measured {ran} of {len(rules)} rules")
        ok((d / "pandera_checks.py").exists() and "NotImplementedError" not in (d / "pandera_checks.py").read_text(encoding="utf-8"),
           "pandera_checks.py is written")
    elif lab == "1.4":
        sc = d / "scorecard.md"
        ok(sc.exists(), "scorecard.md exists (uv run kit/dq.py score 1.4)")
        cfg = read_yaml(d / "scorecard.yml") or {}
        ok(cfg.get("breakdowns"), "scorecard.yml has at least one breakdown")
        ok(cfg.get("trend"), "scorecard.yml shows at least one trend")
        ok((d / "note.md").exists() and len((d / "note.md").read_text(encoding="utf-8").split()) >= 40,
           "note.md: what the headline score hides, in 40 words or more")
    elif lab == "2.1":
        lt = latest(d)
        ok(lt["as_of"] == "2026-03-28", f"the latest run is of today's batch (as of {lt['as_of']})")
        ok(len(lt["warned"]) >= 1, f"at least one rule warned: {', '.join(lt['warned']) or 'none'}")
        ok(len(lt["blocked"]) >= 1, f"at least one rule blocked publication: {', '.join(lt['blocked']) or 'none'}")
        ok(lt["quarantined"] > 0, f"rows in quarantine: {lt['quarantined']}")
        blocked_assets = [k for k, v in lt["assets"].items() if v["status"] == "blocked"]
        ok(blocked_assets, f"blocked and not published: {', '.join(blocked_assets) or 'none'}")
        logs = "".join(p.read_text(encoding="utf-8") for p in (d / "runs").glob("run-*.log"))
        ok(not ID_PATTERN.search(logs), "the run logs carry no member or claim identifier")
        import duckdb
        con = duckdb.connect(str(d / "warehouse.duckdb"), read_only=True)
        qs = [r[0] for r in con.execute("SELECT table_name FROM duckdb_tables() WHERE schema_name = 'quarantine'").fetchall()]
        labels = {r[0] for t in qs for r in con.execute(f"SELECT DISTINCT _classification FROM quarantine.{t}").fetchall()}
        con.close()
        ok(qs and labels and "" not in labels, f"quarantine tables carry the source classification: {', '.join(sorted(labels)) or 'none'}")
        gate = (d / "gate.md").read_text(encoding="utf-8") if (d / "gate.md").exists() else ""
        grows = [r for r in table_rows(gate) if len(r) >= 5 and all(r[:5])]
        ok(len(grows) >= 4, f"gate.md: {len(grows)} rules with severity, action, reason and today's result (4 or more)")
        ok(not ID_PATTERN.search(gate), "gate.md carries no member or claim identifier")
    elif lab == "2.2":
        rules = (read_yaml(d / "rules.yml") or {}).get("rules") or []
        ok(any(r.get("volume") for r in rules), "a volume rule")
        ok(any(r.get("distribution") for r in rules), "a distribution rule")
        ok((d / "note.md").exists(), "note.md: which alarms are real and why the others are not")
    elif lab == "2.3":
        from core import contract as C
        c = C.load(str(d / "contracts" / "claims_feed.odcs.yaml"))
        ok(not C.validate(c), "the contract is valid ODCS (dq.py contract 2.3 validate)")
        keys = {C.sla_key(s) for s in c.get("slaProperties") or []}
        ok("latency" in keys, "a latency (freshness) clause")
        ok({"timetonotify", "timetodetect", "timetorepair"} & keys, "a clause on how fast the producer notifies or repairs")
        ok(any(q.get("dimension") == "completeness" for o in c.get("schema") or [] for q in o.get("quality") or []),
           "a completeness clause as a quality rule")
        ok((c.get("team") or {}).get("name") and c.get("support"), "an owning team and a support channel")
        ok(c.get("version") != "1.0.0", f"the version moved on from 1.0.0 (now {c.get('version')})")
    elif lab == "2.4":
        logs = sorted((d / "ci-logs").glob("*.log")) if (d / "ci-logs").exists() else []
        texts = {p.name: p.read_text(encoding="utf-8") for p in logs}
        b_fail = [n for n, t in texts.items() if "on change-b" in t and "CI: FAILED" in t and "breaking" in t]
        a_pass = [n for n, t in texts.items() if "on change-a" in t and "CI: PASSED" in t]
        ok(b_fail, f"a CI run that rejects change-b for a breaking change: {', '.join(b_fail) or 'none'}")
        ok(a_pass, f"a CI run that accepts change-a: {', '.join(a_pass) or 'none'}")
        bumped = [n for n in a_pass if re.search(r"version \d+\.\d+\.\d+ -> \d+\.\d+\.\d+: bump (minor|patch|major)", texts[n])]
        ok(bumped, "the accepted run shows the version bumped")
        rules = read_yaml(d / "contracts" / "compat_rules.yml") or {}
        ok(len(rules.get("breaking") or []) > 2, f"compat_rules.yml lists {len(rules.get('breaking') or [])} breaking kinds")
        dec = (d / "decision.md").read_text(encoding="utf-8") if (d / "decision.md").exists() else ""
        for h in ("change-a", "change-b", "compat_rules.yml"):
            ok(re.search(rf"^#+\s*{re.escape(h)}", dec, re.M), f"decision.md has a section '{h}'")
        body = re.sub(r"^\([^()]*\)$", "", re.sub(r"^#.*$", "", dec, flags=re.M), flags=re.M)
        ok(len(body.split()) >= 80, f"decision.md: {len(body.split())} words of your own under the headings (80 or more)")
    elif lab == "3.1":
        ev = read_jsonl(d / "runs" / "events.jsonl")
        jobs = {e["job"]["name"] for e in ev if e["eventType"] == "COMPLETE"}
        cfg = read_yaml(d / "pipeline.yml")
        ok(all(a["name"] in jobs for a in cfg["assets"]), f"COMPLETE events from {len(jobs & {a['name'] for a in cfg['assets']})} of {len(cfg['assets'])} pipeline steps")
        cons = [c["name"] for c in cfg.get("consumers") or []]
        ok(all(c in jobs for c in cons), f"events from the consumer jobs: {', '.join(c for c in cons if c in jobs) or 'none'}")
        ok(not [g for g in L.check(ev) if g.startswith("read but never")], "no dataset is read without a producer in the events")
    elif lab == "3.2":
        res = signals.evaluate(d, read_yaml(d / "alerts.yml"))
        inc = read_yaml(d / "incidents.yml")["incidents"]
        hit = sum(any(p["day"].isoformat() == i["day"] and p["signal"] == i["signal"] and p["to"] == i["owner"]
                      for p in res["pages"]) for i in inc)
        ok(len(res["pages"]) <= 10, f"pages over 28 days: {len(res['pages'])} (10 or fewer)")
        ok(hit == len(inc), f"real incidents paged to their owner: {hit} of {len(inc)}")
    elif lab == "3.3":
        text = (d / "impact.md").read_text(encoding="utf-8")
        rows = [r for r in table_rows(text) if len(r) >= 3 and r[0]]
        ok(len(rows) >= 3, f"impact.md lists {len(rows)} assets or jobs")
        ev = read_jsonl(d / "runs" / "events.jsonl")
        known = ({e["job"]["name"] for e in ev} | {f"{e['job']['namespace']}/{e['job']['name']}" for e in ev}
                 | {x["name"] for e in ev for x in (e.get("inputs") or []) + (e.get("outputs") or [])})
        unknown = [r[0].strip("` ") for r in rows if r[0].strip("` ") not in known]
        ok(not unknown, "every listed name appears in the lineage events" + (f" (not found: {', '.join(unknown)})" if unknown else ""))
        ok(all(r[1].strip() for r in rows), "each row says how it is affected (now, at the next run, or not)")
        ok(re.search(r"origin\s*:", text, re.I), "impact.md names the origin")
        ok(not ID_PATTERN.search(text), "impact.md carries no member or claim identifier")
    elif lab == "3.4":
        tl = (d / "drill" / "timeline.md").read_text(encoding="utf-8")
        ok(len(re.findall(r"T\+\d+", tl)) >= 5, f"timeline.md: {len(re.findall(r'T[+]\d+', tl))} entries with T+ minutes (5 or more)")
        notice = (d / "drill" / "notice.md").read_text(encoding="utf-8")
        for h in ("What happened", "What it affects", "What to do", "Next update"):
            ok(re.search(rf"^#+\s*{h}", notice, re.I | re.M), f"notice.md has a section '{h}'")
        words = len(re.sub(r"^#.*$", "", notice, flags=re.M).split())
        ok(words >= 60, f"notice.md: {words} words under the headings (60 or more)")
        ok(not ID_PATTERN.search(notice), "notice.md exposes no member or claim record")
        ok(not re.search(r"\b\d+\.\d{2}\b", notice), "notice.md quotes no amount from a record")
        rv = (d / "drill" / "review.md").read_text(encoding="utf-8")
        for h in ("Summary", "Impact", "Root cause", "What went well", "Actions"):
            ok(re.search(rf"^#+\s*{h}", rv, re.I | re.M), f"review.md has a section '{h}'")
        acts = [r for r in table_rows(rv) if len(r) >= 3 and r[1]]
        ok(len(acts) >= 3, f"review.md: {len(acts)} actions with an owner role (3 or more)")
    elif lab == "capstone":
        ok((d / "rules.yml").exists(), "rules.yml")
        ok(list((d / "contracts").glob("*.yaml")) if (d / "contracts").exists() else False, "a contract in contracts/")
        ok((d / ".github" / "workflows").exists(), "a CI workflow")
        ok((d / "RUNBOOK.md").exists(), "RUNBOOK.md")
    return out


def latest(d: Path) -> dict:
    p = d / "runs" / "latest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"assets": {}, "warned": [], "blocked": [],
                                                                         "quarantined": 0, "as_of": None}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("list", "start", "check"):
        print(__doc__)
        return 2
    if argv[0] == "list":
        ws = workspace()
        for lab in LAB_IDS:
            mark = "started" if (ws / lab).exists() else ""
            print(f"  {lab:<9} {'graded' if lab in GRADED else '':<7} {mark}")
        print(f"workspace: {ws.name} (labs/work unless DAT204_WS is set)")
        return 0
    lab = argv[1]
    d = lab_dir(lab)
    if argv[0] == "start":
        variant = argv[argv.index("--variant") + 1] if "--variant" in argv else "A0"
        if not re.fullmatch(r"[A-Z0-9]{2,6}", variant):
            print("a variant is 2 to 6 capital letters and digits")
            return 2
        data = None
        if lab == "capstone" and "--variant" in argv:
            print("the capstone has no variant code: start it with the provided files, or with --data and the")
            print("folder of files your trainer gave the cohort")
            return 2
        if "--data" in argv:
            if lab != "capstone":
                print("--data is for the capstone only")
                return 2
            data = Path(argv[argv.index("--data") + 1]).resolve()
            missing = [n for n in CAPSTONE_FILES if not (data / n).is_file()]
            if missing:
                print(f"{data.name} does not hold {', '.join(missing)}")
                return 2
        if d.exists():
            if "--discard" not in argv:
                print(f"lab {lab} is already started in {d.name}; add --discard to start again")
                return 1
            _rm(d)
        d.parent.mkdir(parents=True, exist_ok=True)
        what = start_lab(lab, d, variant, data)
        if lab == "capstone":
            variant = "cohort files" if data else "provided files"
        write_text(d / ".lab.json", json.dumps({"lab": lab, "variant": variant}))
        print(f"lab {lab} started in {workspace().name}/{lab} ({'' if lab == 'capstone' else 'variant '}{variant})")
        print(f"  {what}")
        print(f"  folder: {d}")
        return 0
    if not d.exists():
        print(f"lab {lab} is not started")
        return 1
    res = check_lab(lab, d)
    for good, msg in res:
        print(f"  {'ok ' if good else 'NO '} {msg}")
    done = all(g for g, _ in res)
    print(("DONE" if done else "NOT DONE YET") + (" (form only: the trainer marks the content)" if lab in GRADED else ""))
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
