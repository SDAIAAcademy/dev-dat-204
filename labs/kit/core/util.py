"""Paths, files and printing shared by the kit."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[1]
LABS = KIT.parent
COURSE = LABS.parent
LAB_IDS = ["1.1", "1.2", "1.3", "1.4", "2.1", "2.2", "2.3", "2.4", "3.1", "3.2", "3.3", "3.4", "capstone"]
GRADED = {"1.2", "2.1", "2.4", "3.3", "3.4"}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def workspace() -> Path:
    """Where lab folders are made: DAT204_WS, else labs/work inside the course folder (ignored by git)."""
    env = os.environ.get("DAT204_WS")
    return Path(env).resolve() if env else (LABS / "work").resolve()


def lab_dir(lab: str) -> Path:
    if lab not in LAB_IDS:
        sys.exit(f"unknown lab {lab!r}; one of: {', '.join(LAB_IDS)}")
    return workspace() / lab


def need_lab(lab: str) -> Path:
    d = lab_dir(lab)
    if not d.exists():
        sys.exit(f"lab {lab} is not started: run  uv run kit/lab.py start {lab}")
    return d


def read_yaml(p: Path):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def write_yaml(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


def write_text(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def append_jsonl(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, sort_keys=False) + "\n")


def read_jsonl(p: Path) -> list:
    if not p.exists():
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def rel(p: Path, base: Path) -> str:
    """A path for printing and logs: relative, never absolute."""
    try:
        return p.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return p.name


def table(rows: list[list], header: list[str]) -> str:
    cells = [[str(c) for c in header]] + [["" if c is None else str(c) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cells) for i in range(len(header))]
    line = lambda r: "  ".join(c.ljust(w[i]) if i == 0 else c.rjust(w[i]) if re.fullmatch(r"-?[\d.,%]+", c) else c.ljust(w[i]) for i, c in enumerate(r)).rstrip()
    out = [line(cells[0]), "  ".join("-" * x for x in w)]
    out += [line(r) for r in cells[1:]]
    return "\n".join(out)


def pct(x: float) -> str:
    return f"{100 * x:.2f}%"
