"""Synthetic data of the health insurer's claims platform and of its prior-approval pipeline.

Standard library only. The same variant code gives the same bytes on every computer. Every
identifier is a code with a letter prefix (MB-, PV-, CL-, PA-, DX-, PX-, PL-, EG-); there are no
names, no national identifiers, no phone numbers and no real diagnosis or procedure codes.
Amounts are in SAR with two decimals.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import random
from pathlib import Path

START = dt.date(2026, 3, 1)  # batch day 1 (a Sunday); 28 batch days
DAYS = 28
PLANS = ["PL-A", "PL-B", "PL-C"]
REGIONS = ["R1", "R2", "R3", "R4", "R5"]
TIERS = {"T1": 0.95, "T2": 0.90, "T3": 0.85}
CLAIM_TYPES = {"hospital": [("inpatient", 0.4), ("outpatient", 0.6)], "clinic": [("outpatient", 1.0)],
               "pharmacy": [("pharmacy", 1.0)], "lab": [("outpatient", 1.0)]}
ALL_PLANTS = ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12")


def plants_for(variant: str) -> tuple:
    """The defects planted for the profiling lab: all twelve in A0; a cohort variant leaves out three."""
    if variant == "A0":
        return ALL_PLANTS
    left_out = set(random.Random(seed_of(variant, "plant-set")).sample(ALL_PLANTS, 3))
    return tuple(p for p in ALL_PLANTS if p not in left_out)


def seed_of(variant: str, salt: str = "") -> int:
    return int(hashlib.sha256(f"dev-dat-204/{variant}/{salt}".encode()).hexdigest()[:12], 16)


def day(i: int) -> dt.date:
    return START + dt.timedelta(days=i - 1)


def money(x: float) -> str:
    return f"{x:.2f}"


def write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def members_and_providers(rng: random.Random, n_members: int = 4000, n_providers: int = 60):
    members = []
    for i in range(1, n_members + 1):
        plan = rng.choices(PLANS, weights=[50, 35, 15])[0]
        enrol = dt.date(2019, 1, 1) + dt.timedelta(days=rng.randrange(0, 2615))
        status = "active" if rng.random() < 0.95 else "lapsed"
        members.append([f"MB-{i:05d}", plan, rng.randint(1950, 2020), rng.choice(REGIONS),
                        enrol.isoformat(), status, f"EG-{rng.randint(1, 80):03d}"])
    providers = []
    types = ["hospital"] * 10 + ["clinic"] * 30 + ["pharmacy"] * 15 + ["lab"] * 5
    rng.shuffle(types)
    for i in range(1, n_providers + 1):
        start = dt.date(2015, 1, 1) + dt.timedelta(days=rng.randrange(0, 3650))
        providers.append([f"PV-{i:03d}", types[i - 1], rng.choice(REGIONS), rng.choice(list(TIERS)), start.isoformat()])
    return members, providers


def claims_platform(out: Path, variant: str = "A0", plants=ALL_PLANTS, extra: tuple = (), last_day: int = DAYS) -> dict:
    """Write members.csv, providers.csv, claims.csv and claim_lines.csv into out.

    plants: which of the profiling defects D1 to D12 to plant. extra: lab-specific plants
    ("G1" gate batch, "V1" volume drop, "V2" mix shift, "L1" unit error for lineage, "X1" drill
    re-send). Returns a small dictionary of what was planted, for the solutions.
    """
    rng = random.Random(seed_of(variant))
    prng = random.Random(seed_of(variant, "plants"))
    members, providers = members_and_providers(rng)
    active = [m[0] for m in members if m[5] == "active"]
    by_type: dict[str, list[str]] = {}
    for p in providers:
        by_type.setdefault(p[1], []).append(p[0])
    ptype = {p[0]: p[1] for p in providers}
    ptier = {p[0]: p[3] for p in providers}
    pregion = {p[0]: p[2] for p in providers}
    px = []
    for i in range(1, 301):
        kind = "inpatient" if i <= 60 else "outpatient" if i <= 200 else "pharmacy"
        lo, hi = {"inpatient": (400, 6000), "outpatient": (40, 900), "pharmacy": (8, 450)}[kind]
        px.append((f"PX-{i:04d}", kind, round(rng.uniform(lo, hi), 2)))
    px_by_kind: dict[str, list] = {}
    for p in px:
        px_by_kind.setdefault(p[1], []).append(p)
    info: dict = {"variant": variant}
    crng = random.Random(seed_of(variant, "counts"))

    def cnt(k: int) -> int:  # a cohort variant plants other counts; A0 keeps the reference counts
        return k if variant == "A0" else max(3, round(k * crng.uniform(0.6, 1.4)))
    # providers chosen for the planted problems (variant-dependent)
    clinics = sorted(by_type["clinic"])
    info["dx_gap_provider"] = prng.choice(clinics)
    info["gate_provider"] = prng.choice(sorted(by_type["hospital"]))
    info["unit_error_provider"] = prng.choice(sorted(by_type["pharmacy"]))
    prng.choice(["R2", "R3", "R4"])  # kept so the other choices stay the same across kit versions
    weights_ = {"hospital": 3, "clinic": 5, "pharmacy": 4, "lab": 1}
    share: dict[str, int] = {}
    for p in providers:
        share[p[2]] = share.get(p[2], 0) + weights_[p[1]]
    info["volume_region"] = max(sorted(share), key=lambda r: share[r])  # the busiest region's feed goes missing
    info["mix_provider_group"] = sorted(prng.sample(clinics, 4))
    info["resend_providers"] = sorted(prng.sample(sorted(by_type["hospital"]), 3))

    claims, lines = [], []
    n = 0
    weights = {"hospital": 3, "clinic": 5, "pharmacy": 4, "lab": 1}
    pool = [p[0] for p in providers for _ in range(weights[p[1]])]
    for d in range(1, last_day + 1):
        received = day(d)
        dow = received.weekday()  # Monday 0 ... Friday 4, Saturday 5, Sunday 6
        base = 340 if dow == 4 else 520 if dow == 5 else 760
        k = base + rng.randint(-25, 25)
        for _ in range(k):
            pv = rng.choice(pool)
            if "V1" in extra and d == 24 and pregion[pv] == info["volume_region"]:
                continue  # the feed of one region did not arrive on day 24
            n += 1
            cid = f"CL-{n:07d}"
            kinds = CLAIM_TYPES[ptype[pv]]
            ctype = rng.choices([k_[0] for k_ in kinds], weights=[k_[1] for k_ in kinds])[0]
            if "V2" in extra and d == 26 and pv in info["mix_provider_group"]:
                ctype = "pharmacy"  # a provider group re-codes outpatient visits as pharmacy
            lag = rng.choice([0, 0, 1, 1, 1, 2, 3])
            submitted = received - dt.timedelta(days=lag)
            service = submitted - dt.timedelta(days=rng.randint(0, 20))
            dx = f"DX-{rng.randint(1, 120):03d}"
            if rng.random() < 0.01:
                dx = ""
            if "D8" in plants and pv == info["dx_gap_provider"] and d >= 15 and rng.random() < 0.48:
                dx = ""
            status = rng.choices(["approved", "rejected", "pending"], weights=[80, 8, 12])[0]
            if "V2" in extra and d == 26:
                status = rng.choices(["approved", "rejected", "pending"], weights=[52, 8, 40])[0]  # adjudication backlog
            nlines = {"inpatient": rng.randint(3, 8), "outpatient": rng.randint(1, 4), "pharmacy": rng.randint(1, 3)}[ctype]
            total = 0.0
            for ln in range(1, nlines + 1):
                code, _, price = rng.choice(px_by_kind[ctype])
                qty = rng.randint(1, 3)
                unit = price
                if "L1" in extra and pv == info["unit_error_provider"] and d == 28:
                    unit = round(price * 100, 2)  # prices sent in halalas instead of riyals
                amount = round(qty * unit, 2)
                total += amount
                lines.append([cid, ln, code, qty, money(unit), money(amount), received.isoformat()])
            billed = round(total, 2)
            allowed = 0.0 if status == "rejected" else round(billed * TIERS[ptier[pv]] * rng.uniform(0.9, 1.0), 2)
            member = rng.choice(active)
            claims.append([cid, member, pv, service.isoformat(), submitted.isoformat(), received.isoformat(),
                           ctype, dx, money(billed), money(allowed), "SAR", status])
    info["claims_generated"] = len(claims)

    def pick(rows, k, cond=lambda r: True):
        cand = [r for r in rows if cond(r)]
        return prng.sample(cand, min(k, len(cand)))

    lines_by_claim: dict[str, list] = {}
    for ln in lines:
        lines_by_claim.setdefault(ln[0], []).append(ln)
    taken: set[str] = set()

    def fresh(rows, k, cond=lambda r: True):
        out = pick(rows, k, lambda r: r[0] not in taken and cond(r))
        taken.update(r[0] for r in out)
        return out

    early = lambda r: r[5] < day(28).isoformat()
    if "D2" in plants:
        for i, c in enumerate(fresh(claims, cnt(52), early)):
            c[1] = f"MB-{9000 + i:05d}"
    if "D4" in plants:
        for c in fresh(claims, cnt(64), early):
            c[8] = money(float(c[8]) + prng.randint(5, 500))
    if "D6" in plants:
        for c in fresh(claims, cnt(29), lambda r: early(r) and r[11] != "rejected"):
            c[9] = money(float(c[8]) * prng.uniform(1.05, 1.4))
    if "D7" in plants:
        for c in fresh(claims, cnt(23), early):
            sub = dt.date.fromisoformat(c[4])
            c[3] = (sub + dt.timedelta(days=prng.randint(2, 30))).isoformat()
    if "D9" in plants:
        for c in fresh(claims, cnt(12), early):
            c[10] = "sar"
        for c in fresh(claims, cnt(9), early):
            c[10] = ""
    if "D12" in plants:
        for c in fresh(claims, cnt(int(len(claims) * 0.025)), early):
            rec = dt.date.fromisoformat(c[5])
            sub = rec - dt.timedelta(days=prng.randint(31, 75))
            c[4] = sub.isoformat()
            c[3] = (sub - dt.timedelta(days=prng.randint(0, 10))).isoformat()
    if "D5" in plants:
        for ln in pick(lines, cnt(41), lambda r: r[0] not in taken):
            ln[5] = money(float(ln[5]) + prng.choice([-1, 1]) * prng.randint(3, 90))
            # keep the claim total consistent with the altered line so D4 stays separate
            cl = next(c for c in claims if c[0] == ln[0])
            cl[8] = money(sum(float(x[5]) for x in lines_by_claim[ln[0]]))
            taken.add(ln[0])
    if "D3" in plants:
        for i in range(cnt(18)):
            src = prng.choice(lines)
            lines.append([f"CL-{9900000 + i:07d}", 1, src[2], src[3], src[4], src[5], src[6]])
    if "D1" in plants:
        for c in pick(claims, cnt(37), lambda r: early(r)):
            claims.append(list(c))
    # lab-specific plants on batch day 28
    d28 = day(28).isoformat()
    if "G1" in extra:
        gp = info["gate_provider"]
        batch = [c for c in claims if c[5] == d28 and c[11] != "rejected"]
        own = [c for c in batch if c[2] == gp]
        for c in own:
            c[9] = money(float(c[8]) * prng.uniform(1.1, 1.3))  # allowed above billed: new pricing table bug
        info["gate_rows"] = len(own)
        info["batch_rows"] = len([c for c in claims if c[5] == d28])
        orph = pick([c for c in batch if c[2] != gp], 6)
        for i, c in enumerate(orph):
            c[1] = f"MB-{9500 + i:05d}"
        dups = pick([c for c in batch if c[2] != gp], 9)
        for c in dups:
            claims.append(list(c))
    if "X1" in extra:
        resent = [c for c in claims if c[5] == d28 and c[2] in info["resend_providers"]]
        extra_lines = []
        for c in resent:
            for ln in lines_by_claim.get(c[0], []):
                extra_lines.append(list(ln))  # the producer sent the day's lines twice
        lines.extend(extra_lines)
        info["resent_claims"] = len(resent)
        info["resent_lines"] = len(extra_lines)
    if "D10" in plants:
        for m in prng.sample(members, cnt(14)):
            m[2] = 1899
        for m in prng.sample(members, cnt(3)):
            m[2] = 2031
    if "D11" in plants:
        for m in prng.sample(members[:3000], cnt(11)):
            other = [p for p in PLANS if p != m[1]]
            enrol = dt.date.fromisoformat(m[4]) + dt.timedelta(days=prng.randint(30, 200))
            members.append([m[0], prng.choice(other), m[2], m[3], enrol.isoformat(), m[5], m[6]])

    claims.sort(key=lambda r: (r[5], r[0]))
    write_csv(out / "members.csv", ["member_id", "plan_code", "birth_year", "region", "enrol_date", "status",
                                    "employer_group"], members)
    write_csv(out / "providers.csv", ["provider_id", "provider_type", "region", "network_tier", "contract_start"],
              providers)
    write_csv(out / "claims.csv", ["claim_id", "member_id", "provider_id", "service_date", "submitted_date",
                                   "received_date", "claim_type", "dx_code", "amount_billed", "amount_allowed",
                                   "currency", "status"], claims)
    write_csv(out / "claim_lines.csv", ["claim_id", "line_no", "px_code", "qty", "unit_price", "line_amount", "received_date"], lines)
    info["rows"] = {"members": len(members), "providers": len(providers), "claims": len(claims), "claim_lines": len(lines)}
    return info


def prior_approval(out: Path, variant: str = "A0") -> dict:
    """The capstone's provided pipeline: prior-approval requests and decisions (28 batch days)."""
    rng = random.Random(seed_of(variant, "prior-approval"))
    members, providers = members_and_providers(random.Random(seed_of(variant, "pa-people")), 3000, 40)
    active = [m[0] for m in members if m[5] == "active"]
    services = ["imaging", "surgery", "physiotherapy", "specialty-drug", "home-care"]
    requests, decisions = [], []
    n = 0
    for d in range(1, DAYS + 1):
        rec = day(d)
        k = (90 if rec.weekday() == 4 else 160) + rng.randint(-10, 10)
        for _ in range(k):
            n += 1
            rid = f"PA-{n:06d}"
            svc = rng.choice(services)
            urgent = "urgent" if rng.random() < 0.15 else "routine"
            est = round(rng.uniform(300, 40000), 2)
            requests.append([rid, rng.choice(active), rng.choice(providers)[0], rec.isoformat(), svc, urgent, money(est)])
            if rng.random() < 0.9:
                wait = rng.randint(0, 1) if urgent == "urgent" else rng.randint(0, 5)
                dec = rng.choices(["approved", "partial", "declined"], weights=[70, 15, 15])[0]
                amt = est if dec == "approved" else round(est * rng.uniform(0.3, 0.8), 2) if dec == "partial" else 0.0
                role = rng.choice(["clinical reviewer", "senior clinical reviewer", "medical director"])
                if d + wait <= DAYS:  # a decision due after the last batch day is still pending
                    decisions.append([rid, dec, (rec + dt.timedelta(days=wait)).isoformat(), role, money(amt)])
    # defects for the capstone's own profile (counts depend on the variant; the trainer pack lists them)
    prng = random.Random(seed_of(variant, "pa-plants"))
    by_id = {r[0]: r for r in requests}
    info = {}
    picks = prng.sample(range(len(decisions)), 60)
    early, over = picks[:12 + prng.randint(0, 6)], picks[30:40 + prng.randint(0, 5)]
    for i in early:  # decided the day before the request arrived
        r = by_id[decisions[i][0]]
        decisions[i][2] = (dt.date.fromisoformat(r[3]) - dt.timedelta(days=1)).isoformat()
    for i in over:  # approved more than the provider estimated
        r = by_id[decisions[i][0]]
        decisions[i][1] = "approved"
        decisions[i][4] = money(float(r[6]) * 1.5)
    info["decided_before_request"], info["approved_above_estimate"] = len(early), len(over)
    orphans = 7 + prng.randint(0, 5)
    for k in range(orphans):  # decisions for requests the requests feed does not hold
        decisions.append([f"PA-9{k + 1:05d}", "approved", day(DAYS).isoformat(), "clinical reviewer", money(1000.0 + k)])
    info["orphan_decisions"] = orphans
    dups = prng.sample(requests[: len(requests) // 2], 6 + prng.randint(0, 4))
    requests += [list(r) for r in dups]  # a request sent twice
    info["repeated_requests"] = len(dups)
    touched = {decisions[i][0] for i in early + over}
    late = sorted({r[0]: r for r in requests if r[5] == "urgent" and r[0] not in touched}.values())
    slow = prng.sample(late, 15 + prng.randint(0, 8))
    dec_ids = {x[0]: x for x in decisions}
    n_slow = 0
    for r in slow:  # urgent requests decided after three days
        x = dec_ids.get(r[0])
        new = dt.date.fromisoformat(r[3]) + dt.timedelta(days=4)
        if x and new <= day(DAYS):
            x[2] = new.isoformat()
            n_slow += 1
    info["urgent_decided_after_3_days"] = n_slow
    write_csv(out / "members.csv", ["member_id", "plan_code", "birth_year", "region", "enrol_date", "status",
                                    "employer_group"], members)
    write_csv(out / "providers.csv", ["provider_id", "provider_type", "region", "network_tier", "contract_start"],
              providers)
    write_csv(out / "requests.csv", ["request_id", "member_id", "provider_id", "request_date", "service_type",
                                     "urgency", "estimated_cost"], requests)
    write_csv(out / "decisions.csv", ["request_id", "decision", "decision_date", "reviewer_role", "approved_amount"],
              decisions)
    return {"requests": len(requests), "decisions": len(decisions), **info}
