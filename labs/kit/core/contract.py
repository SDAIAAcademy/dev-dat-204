# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Checks for data contracts written in the Open Data Contract Standard (ODCS) v3.

Stand-alone (standard library and PyYAML), so a copy of this file can run in a repository's
continuous integration:

    uv run contract_check.py validate contracts/claims_feed.odcs.yaml
    uv run contract_check.py diff OLD.yaml NEW.yaml [--rules contracts/compat_rules.yml]
    uv run contract_check.py ci contracts/claims_feed.odcs.yaml --base origin/main [--rules ...]

`ci` compares the contract with its version on the base branch, classifies every change as
breaking or compatible with the rules file, and fails when a breaking change is not allowed or
when the version was not bumped as the changes require (major for breaking, minor for
compatible, patch for wording only). The breaking-change rules are the team's, in YAML; the
change kinds are listed in KINDS.
"""
from __future__ import annotations

import re
import subprocess
import sys

import yaml

SLA_NAMES = {"availability": "av", "throughput": "th", "errorrate": "er", "generalavailability": "ga",
             "endofsupport": "es", "endoflife": "el", "retention": "re", "frequency": "fy", "latency": "ly",
             "timetodetect": "td", "timetonotify": "tn", "timetorepair": "tr"}
UNITS = {"d", "day", "days", "h", "hr", "hour", "hours", "m", "min", "minute", "minutes", "y", "yr", "year", "years",
         "%", "percent"}
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
KINDS = {
    "property_removed": "a property was removed (a rename shows as removed plus added)",
    "property_added_optional": "an optional property was added",
    "property_added_required": "a required property was added",
    "type_changed": "a property's logicalType or physicalType changed",
    "required_tightened": "a property changed from optional to required",
    "required_relaxed": "a property changed from required to optional",
    "unique_tightened": "a property became unique",
    "classification_changed": "a property's classification changed",
    "object_removed": "a schema object (table) was removed",
    "object_added": "a schema object (table) was added",
    "sla_loosened": "a service-level value got weaker (longer latency or retention shorter)",
    "sla_tightened": "a service-level value got stronger",
    "sla_removed": "a service-level property was removed",
    "sla_added": "a service-level property was added",
    "quality_removed": "a quality rule was removed",
    "quality_added": "a quality rule was added",
    "owner_changed": "the owning team changed",
    "description_changed": "a description changed",
}
LOWER_IS_STRONGER = {"latency", "frequency", "timetodetect", "timetonotify", "timetorepair", "errorrate"}



HOURS = {"h": 1, "hr": 1, "hour": 1, "hours": 1, "m": 1 / 60, "min": 1 / 60, "minute": 1 / 60, "minutes": 1 / 60,
         "d": 24, "day": 24, "days": 24, "y": 24 * 365, "yr": 24 * 365, "year": 24 * 365, "years": 24 * 365}


def norm(value, unit) -> float:
    """A service-level value in hours when its unit is a duration, else the number itself."""
    return float(value) * HOURS.get(str(unit).lower(), 1) if unit is not None else float(value)


def load(path_or_text: str, text: bool = False) -> dict:
    data = yaml.safe_load(path_or_text if text else open(path_or_text, encoding="utf-8").read())
    return data or {}


def sla_key(p: dict) -> str:
    name = str(p.get("property", "")).replace("_", "").lower()
    for full, short in SLA_NAMES.items():
        if name in (full, short):
            return full
    return name


def validate(c: dict) -> list[str]:
    """Problems with a contract's form (empty list when it is valid for this course)."""
    out = []
    for k in ("apiVersion", "kind", "id", "version", "status"):
        if not c.get(k):
            out.append(f"missing required field {k}")
    if c.get("kind") and c["kind"] != "DataContract":
        out.append("kind must be DataContract")
    if c.get("apiVersion") and not str(c["apiVersion"]).startswith("v3."):
        out.append("apiVersion must be an ODCS v3 version such as v3.2.0")
    if c.get("version") and not SEMVER.match(str(c["version"])):
        out.append(f"version {c['version']!r} is not MAJOR.MINOR.PATCH")
    for obj in c.get("schema") or []:
        if not obj.get("name"):
            out.append("a schema object has no name")
        for p in obj.get("properties") or []:
            if not p.get("name"):
                out.append(f"{obj.get('name')}: a property has no name")
            if not p.get("logicalType"):
                out.append(f"{obj.get('name')}.{p.get('name')}: no logicalType")
    for s in c.get("slaProperties") or []:
        if sla_key(s) not in SLA_NAMES:
            out.append(f"slaProperties: {s.get('property')!r} is not a standard property name")
        if s.get("unit") is not None and str(s["unit"]).lower() not in UNITS:
            out.append(f"slaProperties {s.get('property')}: unit {s['unit']!r} is not recognised")
    return out


def props(c: dict) -> dict:
    out = {}
    for obj in c.get("schema") or []:
        for p in obj.get("properties") or []:
            out[(obj.get("name"), p.get("name"))] = p
    return out


def diff(old: dict, new: dict) -> list[tuple[str, str]]:
    """Every change from old to new, as (kind, where)."""
    ch = []
    o_objs = {o.get("name") for o in old.get("schema") or []}
    n_objs = {o.get("name") for o in new.get("schema") or []}
    ch += [("object_removed", n) for n in sorted(o_objs - n_objs)]
    ch += [("object_added", n) for n in sorted(n_objs - o_objs)]
    op, np_ = props(old), props(new)
    for k in sorted(set(op) - set(np_)):
        if k[0] in n_objs:
            ch.append(("property_removed", f"{k[0]}.{k[1]}"))
    for k in sorted(set(np_) - set(op)):
        if k[0] in o_objs:
            ch.append(("property_added_required" if np_[k].get("required") else "property_added_optional", f"{k[0]}.{k[1]}"))
    for k in sorted(set(op) & set(np_)):
        a, b = op[k], np_[k]
        where = f"{k[0]}.{k[1]}"
        if a.get("logicalType") != b.get("logicalType") or a.get("physicalType") != b.get("physicalType"):
            ch.append(("type_changed", where))
        if bool(a.get("required")) != bool(b.get("required")):
            ch.append(("required_tightened" if b.get("required") else "required_relaxed", where))
        if not a.get("unique") and b.get("unique"):
            ch.append(("unique_tightened", where))
        if a.get("classification") != b.get("classification"):
            ch.append(("classification_changed", where))
        if a.get("description") != b.get("description"):
            ch.append(("description_changed", where))
        if (a.get("quality") or []) != (b.get("quality") or []):
            ch.append(("quality_removed" if len(a.get("quality") or []) > len(b.get("quality") or []) else "quality_added", where))
    os_ = {(sla_key(s), s.get("element")): s for s in old.get("slaProperties") or []}
    ns_ = {(sla_key(s), s.get("element")): s for s in new.get("slaProperties") or []}
    for k in sorted(set(os_) - set(ns_), key=str):
        ch.append(("sla_removed", k[0]))
    for k in sorted(set(ns_) - set(os_), key=str):
        ch.append(("sla_added", k[0]))
    for k in sorted(set(os_) & set(ns_), key=str):
        a, b = os_[k], ns_[k]
        try:
            va, vb = norm(a.get("value"), a.get("unit")), norm(b.get("value"), b.get("unit"))
        except (TypeError, ValueError):
            if a.get("value") != b.get("value"):
                ch.append(("sla_loosened", k[0]))
            continue
        if va != vb:
            stronger = (vb < va) if k[0] in LOWER_IS_STRONGER else (vb > va)
            ch.append(("sla_tightened" if stronger else "sla_loosened", k[0]))
    if (old.get("team") or {}).get("name") != (new.get("team") or {}).get("name"):
        ch.append(("owner_changed", "team"))
    if (old.get("description") or {}) != (new.get("description") or {}):
        ch.append(("description_changed", "description"))
    return ch


def classify(changes, rules: dict) -> list[tuple[str, str, str]]:
    breaking = set(rules.get("breaking") or [])
    unknown = set(rules.get("breaking") or []) | set(rules.get("compatible") or []) | set(rules.get("wording") or [])
    unknown -= set(KINDS)
    if unknown:
        raise SystemExit(f"compat rules name unknown change kinds: {sorted(unknown)}; known: {sorted(KINDS)}")
    wording = set(rules.get("wording") or ["description_changed"])
    out = []
    for kind, where in changes:
        cls = "breaking" if kind in breaking else "wording" if kind in wording else "compatible"
        out.append((cls, kind, where))
    return out


def required_bump(classified) -> str:
    kinds = {c[0] for c in classified}
    return "major" if "breaking" in kinds else "minor" if "compatible" in kinds else "patch" if kinds else "none"


def bump_of(old_v: str, new_v: str) -> str:
    a, b = SEMVER.match(str(old_v)), SEMVER.match(str(new_v))
    if not a or not b:
        return "invalid"
    a, b = tuple(map(int, a.groups())), tuple(map(int, b.groups()))
    if b == a:
        return "none"
    if b[0] == a[0] + 1 and b[1] == 0 and b[2] == 0:
        return "major"
    if b[0] == a[0] and b[1] == a[1] + 1 and b[2] == 0:
        return "minor"
    if b[0] == a[0] and b[1] == a[1] and b[2] == a[2] + 1:
        return "patch"
    return "invalid"


def ci(path: str, base: str, rules: dict) -> int:
    new = load(path)
    print(f"contract: {path} version {new.get('version')}")
    probs = validate(new)
    for p in probs:
        print(f"  FORM  {p}")
    try:
        old_text = subprocess.run(["git", "show", f"{base}:{path}"], capture_output=True, text=True,
                                  check=True, encoding="utf-8").stdout
    except subprocess.CalledProcessError:
        print(f"  no version of {path} on {base}: a new contract")
        print("RESULT: " + ("FAIL" if probs else "PASS"))
        return 1 if probs else 0
    old = load(old_text, text=True)
    cl = classify(diff(old, new), rules)
    for c in cl:
        print(f"  {c[0]:<10} {c[1]:<24} {c[2]}")
    need = required_bump(cl)
    got = bump_of(old.get("version"), new.get("version"))
    print(f"  version {old.get('version')} -> {new.get('version')}: bump {got}, the changes need {need}")
    fails = list(probs)
    order = ["none", "patch", "minor", "major"]
    if got == "invalid":
        fails.append("the version must move by one step of MAJOR.MINOR.PATCH")
    elif order.index(got) < order.index(need):
        fails.append(f"the changes need a {need} version bump")
    elif got != need:
        fails.append(f"bump {got} is larger than the changes need ({need})")
    if need == "major" and not rules.get("allow_breaking", False):
        fails.append("breaking changes are not accepted on this contract: keep the old field and add the new one "
                     "(expand, migrate, then contract), or agree a new major version with every consumer first")
    for f in fails:
        print(f"  REJECT {f}")
    print("RESULT: " + ("FAIL" if fails else "PASS"))
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("validate", "diff", "ci"):
        print(__doc__)
        return 2
    rules = {}
    if "--rules" in argv:
        i = argv.index("--rules")
        rules = load(argv[i + 1])
        del argv[i:i + 2]
    if argv[0] == "validate":
        probs = validate(load(argv[1]))
        for p in probs:
            print("  " + p)
        print("valid" if not probs else f"{len(probs)} problems")
        return 1 if probs else 0
    if argv[0] == "diff":
        for c in classify(diff(load(argv[1]), load(argv[2])), rules):
            print(f"{c[0]:<10} {c[1]:<24} {c[2]}")
        return 0
    base = argv[argv.index("--base") + 1] if "--base" in argv else "origin/main"
    return ci(argv[1], base, rules)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
