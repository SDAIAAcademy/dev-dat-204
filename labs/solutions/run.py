"""Run every lab of the course in full from a fresh start, apply the reference solutions, and
check that the results are the ones the solutions describe (variant A0).

    uv run solutions/run.py            all labs
    uv run solutions/run.py 2.1 3.3    some labs

Run from the labs folder. It works in DAT204_WS if set, else in labs/work/solutions-run, and
starts each lab with --discard, so it never touches a participant's own lab folders unless
DAT204_WS points at them. Commits in lab repositories are made as "Participant A".
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
SOL = LABS / "solutions"
os.environ.setdefault("DAT204_WS", str(LABS / "work" / "solutions-run"))
WS = Path(os.environ["DAT204_WS"])
PARTICIPANT = ["-c", "user.name=Participant A", "-c", "user.email=participant-a@example.invalid",
               "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]
FAILS: list[str] = []


def sh(*args: str, ok_codes=(0,)) -> str:
    p = subprocess.run([sys.executable, *args], cwd=LABS, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    out = p.stdout + p.stderr
    if p.returncode not in ok_codes:
        print(out)
        raise SystemExit(f"command failed ({p.returncode}): {' '.join(args)}")
    return out


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *PARTICIPANT, *args], check=True, capture_output=True)


def expect(lab: str, text: str, *patterns: str) -> None:
    for pat in patterns:
        if not re.search(pat, text, re.M):
            FAILS.append(f"{lab}: expected /{pat}/")


def start(lab: str) -> Path:
    sh("kit/lab.py", "start", lab, "--discard")
    return WS / lab


def copy(src: str, lab: str, dst: str = "") -> None:
    s, d = SOL / src, WS / lab / dst
    if s.is_dir():
        shutil.copytree(s, d, dirs_exist_ok=True)
    else:
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(s, d if dst else d / s.name)


def lab_11():
    start("1.1")
    copy("1.1/mapping.md", "1.1")
    expect("1.1", sh("kit/lab.py", "check", "1.1"), r"matches the reference on 8 of 8", r"^DONE")


def lab_12():
    start("1.2")
    copy("1.2/profile.sql", "1.2")
    copy("1.2/proposals.md", "1.2")
    out = sh("kit/dq.py", "sql", "1.2", "profile.sql")
    expect("1.2", out, r"^37\s+37$", r"^52\s+52$", r"^18$", r"^29\s+23\s+469$", r"^41$", r"^64$",
           r"^PV-024\s+0\.011\s+0\.495$", r"^17\s+11\s+11$", r"^sar\s+12$")
    expect("1.2", sh("kit/lab.py", "check", "1.2"), r"^DONE")


def lab_13():
    start("1.3")
    copy("1.3/rules.yml", "1.3")
    copy("1.3/pandera_checks.py", "1.3")
    out = sh("kit/dq.py", "run", "1.3")
    expect("1.3", out, r"warned: R09, R10 \| blocked: none")  # the planted claim defects stay under the batch thresholds
    out = sh("kit/dq.py", "pandera", "1.3")
    expect("1.3", out, r"allowed_not_above_billed\s+29", r"equal_to\(SAR\)\s+12", r"not_nullable\s+9")
    expect("1.3", sh("kit/lab.py", "check", "1.3"), r"^DONE")


def lab_14():
    start("1.4")
    copy("1.4/scorecard.yml", "1.4")
    copy("1.4/note.md", "1.4")
    sh("kit/dq.py", "score", "1.4")
    sc = (WS / "1.4" / "scorecard.md").read_text(encoding="utf-8")
    expect("1.4", sc, r"Overall score \(weighted\): \*\*99\.59\*\*", r"\| PV-024 \| 186 \| 50\.54 \|")
    expect("1.4", sh("kit/lab.py", "check", "1.4"), r"^DONE")


def lab_21():
    start("2.1")
    copy("2.1/rules.yml", "2.1")
    copy("2.1/gate.md", "2.1")
    out = sh("kit/dq.py", "run", "2.1", "--as-of", "2026-03-28")
    expect("2.1", out, r"warned: R09, R10, R01, R02 \| blocked: R03 \| rows quarantined: 15",
           r"mart\.provider_payments\s+(not published|skipped)")
    expect("2.1", sh("kit/lab.py", "check", "2.1"), r"^DONE")


def lab_22():
    start("2.2")
    copy("2.2/rules.yml", "2.2")
    copy("2.2/note.md", "2.2")
    out = sh("kit/dq.py", "anomalies", "2.2")
    expect("2.2", out, r"^2026-03-24\s+Tue\s+V01\s+0\.672", r"^2026-03-26\s+Thu\s+V02", r"^2026-03-26\s+Thu\s+V03",
           r"^alarms: 3$")
    expect("2.2", sh("kit/lab.py", "check", "2.2"), r"^DONE")


def lab_23():
    start("2.3")
    copy("2.3/contracts", "2.3", "contracts")
    out = sh("kit/dq.py", "contract", "2.3", "validate")
    expect("2.3", out, r"valid")
    out = sh("kit/dq.py", "contract", "2.3", "test", ok_codes=(0, 1))
    expect("2.3", out, r"FAIL\s+raw\.claims\.claim_id unique: 37 repeated", r"FAIL\s+raw\.claims\.currency required: 9 empty")
    expect("2.3", sh("kit/lab.py", "check", "2.3"), r"^DONE")


def lab_24():
    repo = start("2.4")
    out = sh("kit/dq.py", "ci", "2.4", "--ref", "change-b", ok_codes=(0, 1))
    expect("2.4", out, r"CI: PASSED")  # the starting rules let the break through
    shutil.copy(SOL / "2.4" / "compat_rules.yml", repo / "contracts" / "compat_rules.yml")
    shutil.copy(SOL / "2.4" / "decision.md", repo / "decision.md")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "Treat type, requirement and service-level changes as breaking")
    out = sh("kit/dq.py", "ci", "2.4", "--ref", "change-b", ok_codes=(0, 1))
    expect("2.4", out, r"breaking\s+type_changed\s+claims\.amount_allowed", r"CI: FAILED")
    git(repo, "switch", "-q", "change-a")
    path = repo / "contracts" / "claims_feed.odcs.yaml"
    path.write_text(path.read_text(encoding="utf-8").replace("version: 1.1.0", "version: 1.2.0"), encoding="utf-8")
    git(repo, "commit", "-q", "-am", "Bump the claims feed contract to 1.2.0 for two compatible changes")
    git(repo, "switch", "-q", "main")
    out = sh("kit/dq.py", "ci", "2.4", "--ref", "change-a", ok_codes=(0, 1))
    expect("2.4", out, r"bump minor, the changes need minor", r"CI: PASSED")
    expect("2.4", sh("kit/lab.py", "check", "2.4"), r"^DONE")


def lab_31():
    start("3.1")
    copy("3.1/pipeline.yml", "3.1")
    sh("kit/dq.py", "run", "3.1")
    for c in ("actuarial_monthly_pack", "provider_payment_run", "fraud_scoring_job"):
        sh("kit/dq.py", "consume", "3.1", c)
    expect("3.1", sh("kit/dq.py", "lineage", "3.1", "--check"), r"32 events, 16 jobs")
    expect("3.1", sh("kit/lab.py", "check", "3.1"), r"^DONE")


def lab_32():
    start("3.2")
    copy("3.2/alerts.yml", "3.2")
    out = sh("kit/dq.py", "alerts", "3.2")
    expect("3.2", out, r"^pages: 3 ", r"real incidents paged to their owner: 3 of 3")
    expect("3.2", sh("kit/lab.py", "check", "3.2"), r"^DONE")


def lab_33():
    start("3.3")
    copy("3.3/impact.md", "3.3")
    out = sh("kit/dq.py", "sql", "3.3",
             "SELECT COUNT(*) AS n, MEDIAN(l.unit_price) AS med FROM stg.claim_lines l JOIN stg.claims c USING (claim_id) "
             "WHERE c.provider_id = 'PV-027' AND l.received_date = DATE '2026-03-28'")
    expect("3.3", out, r"^14\s+24445\.00?$")
    out = sh("kit/dq.py", "sql", "3.3", "SELECT payable FROM mart.provider_payments WHERE provider_id = 'PV-027'")
    expect("3.3", out, r"^677765\.95$")
    ev = sh("kit/dq.py", "lineage", "3.3", "--events")
    expect("3.3", ev, r"^59\s+START\s+consumers/actuarial_monthly_pack", r"^61\s+START\s+consumers/provider_payment_run",
           r"^31\s+START\s+consumers/fraud_scoring_job")
    expect("3.3", sh("kit/lab.py", "check", "3.3"), r"^DONE")


def lab_34():
    start("3.4")
    copy("3.4/drill", "3.4", "drill")
    out = sh("kit/dq.py", "sql", "3.4",
             "SELECT ROUND(SUM((lines_total - amount_billed) * CASE network_tier WHEN 'T1' THEN 0.95 WHEN 'T2' THEN 0.90 "
             "ELSE 0.85 END), 2) AS over, COUNT(*) AS claims FROM core.fct_claims WHERE received_date = DATE '2026-03-28' "
             "AND amount_billed <> lines_total AND status = 'approved'")
    expect("3.4", out, r"^153953\.86\s+13$")
    out = sh("kit/dq.py", "sql", "3.4",
             "SELECT COUNT(*) AS rows_, COUNT(DISTINCT l.claim_id || '-' || l.line_no) AS lines FROM stg.claim_lines l "
             "JOIN stg.claims c USING (claim_id) WHERE l.received_date = DATE '2026-03-28' "
             "AND c.provider_id IN ('PV-033', 'PV-036', 'PV-042')")
    expect("3.4", out, r"^114\s+57$")
    expect("3.4", sh("kit/dq.py", "results", "3.4"), r"R12\s+core\.fct_claims\s+consistency\s+17\s+530")
    expect("3.4", sh("kit/lab.py", "check", "3.4"), r"^DONE")


def capstone():
    start("capstone")
    out = sh("kit/dq.py", "inject", "capstone", "kit/scenarios/practice.yml")
    expect("capstone", out, r"scenario applied")
    out = sh("kit/dq.py", "run", "capstone")
    expect("capstone", out, r"mart\.approved_by_provider\s+published")
    out = sh("kit/dq.py", "sql", "capstone", "SELECT COUNT(*) FROM stg.requests WHERE urgency IN ('URGENT', 'ROUTINE')")
    expect("capstone", out, r"^167$")


LABS_RUN = {"1.1": lab_11, "1.2": lab_12, "1.3": lab_13, "1.4": lab_14, "2.1": lab_21, "2.2": lab_22, "2.3": lab_23,
            "2.4": lab_24, "3.1": lab_31, "3.2": lab_32, "3.3": lab_33, "3.4": lab_34, "capstone": capstone}


def main(argv: list[str]) -> int:
    todo = argv or list(LABS_RUN)
    t0 = time.time()
    for lab in todo:
        t = time.time()
        n = len(FAILS)
        LABS_RUN[lab]()
        print(f"  {lab:<9} {'ok' if len(FAILS) == n else 'MISMATCH'}  ({time.time() - t:.0f} s)")
    for f in FAILS:
        print("  " + f)
    print(f"{len(todo)} labs, {len(FAILS)} mismatches; took about {time.time() - t0:.0f} s (machine-dependent)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
