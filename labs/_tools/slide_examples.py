"""The numbers on the slides, computed. Run from the labs folder:

    uv run _tools/slide_examples.py

The slides use parallel examples, never the labs' claims data: the health insurer's premium
billing feed (employer groups are invoiced each month and pay) and its provider directory feed.
This script makes a small synthetic billing data set with a fixed seed, plants a few defects,
and prints every figure a slide quotes, section by section. Codes only, no names.
"""
from __future__ import annotations

import datetime as dt
import random
import statistics
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
from core import contract as C  # noqa: E402

rng = random.Random(20270)
START = dt.date(2026, 2, 1)
DAYS = 28


def billing():
    groups = [f"EG-{i:03d}" for i in range(1, 81)]
    invoices, lines, payments = [], [], []
    n = 0
    for d in range(DAYS):
        day = START + dt.timedelta(days=d)
        k = 12 if day.weekday() == 4 else 40 if day.weekday() == 5 else 60
        k += rng.randint(-4, 4)
        if d == 24:
            k = int(k * 0.6)  # one billing run did not finish
        for _ in range(k):
            n += 1
            inv = f"IV-{n:06d}"
            grp = rng.choice(groups)
            nl = rng.randint(1, 4)
            total = 0.0
            for ln in range(1, nl + 1):
                amt = round(rng.uniform(800, 9000), 2)
                total += amt
                lines.append((inv, ln, amt))
            total = round(total, 2)
            due = day + dt.timedelta(days=30)
            ref = f"PR-{rng.randint(1, 900):04d}"
            if day.weekday() == 5 and rng.random() < 0.3:
                ref = None  # the Saturday billing run leaves the policy reference empty on some invoices
            elif rng.random() < 0.01:
                ref = None
            invoices.append((inv, grp, day, due, total, "SAR", ref))
            if rng.random() < 0.85:
                payments.append((f"PY-{n:06d}", inv, day + dt.timedelta(days=rng.randint(1, 25)), total))
    # planted defects
    for i in rng.sample(range(len(invoices)), 14):
        invoices.append(invoices[i])  # an invoice issued twice
    for k in range(9):
        payments.append((f"PY-9{k:05d}", f"IV-9{k:05d}", START + dt.timedelta(days=27), 1000.0))  # unknown invoice
    for i in rng.sample(range(len(invoices)), 6):
        iv = list(invoices[i])
        iv[3] = iv[2] - dt.timedelta(days=3)  # due before issued
        invoices[i] = tuple(iv)
    return invoices, lines, payments


def con_with_data():
    inv, lines, pay = billing()
    con = duckdb.connect()
    con.execute("CREATE TABLE invoices (invoice_id VARCHAR, group_id VARCHAR, issued DATE, due DATE, amount DECIMAL(12,2), currency VARCHAR, policy_ref VARCHAR)")
    con.executemany("INSERT INTO invoices VALUES (?, ?, ?, ?, ?, ?, ?)", inv)
    con.execute("CREATE TABLE invoice_lines (invoice_id VARCHAR, line_no INTEGER, amount DECIMAL(12,2))")
    con.executemany("INSERT INTO invoice_lines VALUES (?, ?, ?)", lines)
    con.execute("CREATE TABLE payments (payment_id VARCHAR, invoice_id VARCHAR, paid DATE, amount DECIMAL(12,2))")
    con.executemany("INSERT INTO payments VALUES (?, ?, ?, ?)", pay)
    return con


def show(con, title, sql):
    print(f"\n## {title}\n{sql.strip()}")
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print(" | ".join(cols))
    for r in rows:
        print(" | ".join(str(x) for x in r))
    return rows


def main():
    con = con_with_data()
    print("# Day 1")
    show(con, "Column profile of invoices",
         "SELECT COUNT(*) AS rows_, COUNT(DISTINCT invoice_id) AS distinct_ids, COUNT(*) - COUNT(policy_ref) AS no_policy_ref FROM invoices")
    show(con, "Relationship: payments with no invoice",
         "SELECT (SELECT COUNT(*) FROM payments) AS payments, COUNT(*) AS orphan_payments, ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM payments), 2) AS pct FROM payments p WHERE NOT EXISTS (SELECT 1 FROM invoices i WHERE i.invoice_id = p.invoice_id)")
    show(con, "Dependency: empty policy_ref by weekday of issue",
         "SELECT dayname(issued) AS day, COUNT(*) AS rows_, ROUND(AVG(CASE WHEN policy_ref IS NULL THEN 1.0 ELSE 0 END), 3) AS empty_share "
         "FROM invoices GROUP BY 1, isodow(issued) ORDER BY isodow(issued)")
    show(con, "Rule: due date on or after issue date, whole table and newest day",
         "SELECT COUNT(*) FILTER (WHERE due < issued) AS bad_all, COUNT(*) FILTER (WHERE due < issued AND issued = DATE '2026-02-28') AS bad_newest, "
         "COUNT(*) FILTER (WHERE issued = DATE '2026-02-28') AS rows_newest FROM invoices")
    # scorecard: three share rules, equal weights against the finance team's weights
    share = {}
    share["B1 policy_ref present"] = con.execute("SELECT AVG(CASE WHEN policy_ref IS NULL THEN 0.0 ELSE 1 END) FROM invoices").fetchone()[0]
    share["B2 due after issued"] = con.execute("SELECT AVG(CASE WHEN due < issued THEN 0.0 ELSE 1 END) FROM invoices").fetchone()[0]
    share["B3 payment has invoice"] = con.execute("SELECT AVG(CASE WHEN invoice_id IN (SELECT invoice_id FROM invoices) THEN 1.0 ELSE 0 END) FROM payments").fetchone()[0]
    weights = {"B1 policy_ref present": 1, "B2 due after issued": 1, "B3 payment has invoice": 3}
    print("\n## Scorecard")
    for k, v in share.items():
        print(f"{k} | {100 * float(v):.2f} | weight {weights[k]}")
    print(f"headline, equal weights | {100 * statistics.mean(float(v) for v in share.values()):.2f}")
    wsum = sum(weights.values())
    print(f"headline, B3 weighted 3 | {100 * sum(float(share[k]) * w for k, w in weights.items()) / wsum:.2f}")
    show(con, "Trend: B1 by issue day, last two weeks",
         "SELECT issued, dayname(issued) AS day, ROUND(100 * AVG(CASE WHEN policy_ref IS NULL THEN 0.0 ELSE 1 END), 1) AS b1 "
         "FROM invoices WHERE issued >= DATE '2026-02-15' GROUP BY 1, 2 ORDER BY 1")
    show(con, "Breakdown: B1 on each Saturday of the month",
         "SELECT issued, ROUND(100 * AVG(CASE WHEN policy_ref IS NULL THEN 0.0 ELSE 1 END), 1) AS b1 "
         "FROM invoices WHERE dayname(issued) = 'Saturday' GROUP BY 1 ORDER BY 1")
    dup = con.execute("SELECT COUNT(*) - COUNT(DISTINCT invoice_id) FROM invoices").fetchone()[0]
    print(f"repeated invoices | {dup}")
    print("\n# Day 2")
    rows = show(con, "Invoices per issue day, last two weeks",
                "SELECT issued, dayname(issued) AS day, COUNT(DISTINCT invoice_id) AS n FROM invoices WHERE issued >= DATE '2026-02-15' GROUP BY 1, 2 ORDER BY 1")
    counts = {r[0]: r[1] for r in con.execute("SELECT issued, COUNT(DISTINCT invoice_id) FROM invoices GROUP BY 1").fetchall()}
    print("\n## Volume ratios: previous day (alarm under 0.70) against the same weekday, median of two weeks (alarm under 0.75)")
    for day in sorted(counts):
        prev = counts.get(day - dt.timedelta(days=1))
        same = [counts.get(day - dt.timedelta(days=7 * k)) for k in (1, 2)]
        same = [x for x in same if x]
        if prev and len(same) == 2:
            r1, r2 = counts[day] / prev, counts[day] / statistics.median(same)
            flag = ("  <- previous-day alarm" if r1 < 0.7 else "") + ("  <- same-weekday alarm" if r2 < 0.75 else "")
            print(f"{day} {day.strftime('%a')} | {r1:.2f} | {r2:.2f}{flag}")
    # a mix shift: the share of adjustment invoices, from a second generator so the figures above do not move
    rng2 = random.Random(20271)
    kinds = []
    for inv_id, issued in sorted(set(con.execute("SELECT invoice_id, issued FROM invoices").fetchall())):
        p_adj = 0.30 if issued == dt.date(2026, 2, 23) else 0.06  # a re-rating run issued adjustments on one day
        kinds.append((inv_id, "adjustment" if rng2.random() < p_adj else "standard"))
    con.execute("CREATE TABLE invoice_kind (invoice_id VARCHAR, kind VARCHAR)")
    con.executemany("INSERT INTO invoice_kind VALUES (?, ?)", kinds)
    show(con, "Distribution: share of adjustment invoices by issue day, and its change against the median of the seven days before",
         "WITH d AS (SELECT i.issued, AVG(CASE WHEN k.kind = 'adjustment' THEN 1.0 ELSE 0 END) AS share "
         "FROM (SELECT DISTINCT invoice_id, issued FROM invoices) i JOIN invoice_kind k USING (invoice_id) GROUP BY 1), "
         "w AS (SELECT issued, share, MEDIAN(share) OVER (ORDER BY issued ROWS BETWEEN 7 PRECEDING AND 1 PRECEDING) AS base FROM d) "
         "SELECT issued, dayname(issued) AS day, ROUND(share, 3) AS share, ROUND(share - base, 3) AS change "
         "FROM w WHERE issued >= DATE '2026-02-15' ORDER BY 1")
    print("\n## Provider directory contract: a change and its classification")
    old = {"apiVersion": "v3.2.0", "kind": "DataContract", "id": "provider-directory", "version": "2.3.0", "status": "active",
           "schema": [{"name": "providers", "properties": [
               {"name": "provider_id", "logicalType": "string", "required": True},
               {"name": "specialty", "logicalType": "string", "required": True},
               {"name": "phone_ext", "logicalType": "string", "required": False},
               {"name": "tier", "logicalType": "string", "required": True}]}],
           "slaProperties": [{"property": "latency", "value": 1, "unit": "d"}]}
    import copy
    new = copy.deepcopy(old)
    props = new["schema"][0]["properties"]
    props[:] = [p for p in props if p["name"] != "phone_ext"]
    props.append({"name": "accepts_new_members", "logicalType": "boolean", "required": False})
    new["slaProperties"][0]["value"] = 2
    new["version"] = "2.4.0"
    rules = {"breaking": ["property_removed", "object_removed", "type_changed", "required_tightened", "sla_loosened"]}
    cl = C.classify(C.diff(old, new), rules)
    for c in cl:
        print(f"{c[0]:<10} {c[1]:<24} {c[2]}")
    print(f"needs {C.required_bump(cl)}; got {C.bump_of(old['version'], new['version'])}")


if __name__ == "__main__":
    main()
