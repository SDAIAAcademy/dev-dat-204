"""A local stand-in for a hosted CI service: runs the workflow committed on main against a fresh
clone of a branch, as a CI service checks a pull request into main.

It reads the workflow from main, merges the branch with main in the clone (a pull request is
checked as that merge), treats `uses:` steps as provided (checkout and the uv
installer) and runs each line of every `run:` step in the clone. It is not GitHub Actions: the
same file runs there unchanged, which the capstone shows on the participant's own repository.
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
from pathlib import Path

import yaml

from .util import write_text


def _rm(path: Path) -> None:
    def onerror(func, p, _):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        shutil.rmtree(path, onerror=onerror)


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True,
                          encoding="utf-8").stdout


def run(repo: Path, ref: str, logdir: Path, workflow: str = ".github/workflows/contract.yml") -> int:
    text = git(repo, "show", f"main:{workflow}")
    wf = yaml.safe_load(text)
    sha = git(repo, "rev-parse", "--short", ref).strip()
    work = repo.parent / ".ci"
    work.mkdir(exist_ok=True)
    clone = work / f"{ref.replace('/', '-')}-{sha}"
    _rm(clone)
    subprocess.run(["git", "clone", "-q", str(repo), str(clone)], check=True)
    subprocess.run(["git", "-C", str(clone), "checkout", "-q", sha], check=True)
    out = [f"workflow {workflow} (from main) on {ref} at {sha}"]
    code = 0
    if ref != "main":
        # a pull request is checked as the merge of the branch into main, so main's rules apply
        m = subprocess.run(["git", "-C", str(clone), "-c", "user.name=Local CI", "-c", "user.email=ci@example.invalid",
                            "-c", "commit.gpgsign=false", "merge", "-q", "--no-edit", "origin/main"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if m.returncode != 0:
            out += [f"  {ref} does not merge cleanly into main: bring main into the branch first", "CI: FAILED"]
            code = 2
        else:
            out.append(f"checked as the merge of {ref} into main, as a pull request is")
    jobs = (wf.get("jobs") or {}) if code == 0 else {}
    for jname, job in jobs.items():
        out.append(f"job {jname}")
        ran = 0
        for step in job.get("steps") or []:
            if "uses" in step:
                out.append(f"  provided: {step['uses']}")
                continue
            for line in str(step.get("run", "")).splitlines():
                if not line.strip():
                    continue
                ran += 1
                out.append(f"  $ {line}")
                p = subprocess.run(line, shell=True, cwd=clone, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace")
                body = (p.stdout + p.stderr).strip()
                out += ["    " + x for x in body.splitlines() if x.strip()]
                if p.returncode != 0:
                    out.append(f"  step failed with exit code {p.returncode}")
                    code = 1
                    break
            if code:
                break
        if ran == 0:
            out.append("  the job ran no command: it checked nothing")
            code = 1
    if code != 2:
        out.append("CI: " + ("FAILED" if code else "PASSED"))
    logdir.mkdir(parents=True, exist_ok=True)
    n = len(list(logdir.glob("*.log"))) + 1
    log = logdir / f"{n:02d}-{ref.replace('/', '-')}.log"
    text_out = "\n".join(out) + "\n"
    # logs never keep absolute paths
    text_out = text_out.replace(str(clone), ".").replace(clone.as_posix(), ".")
    write_text(log, text_out)
    print(text_out, end="")
    print(f"log: ci-logs/{log.name}")
    _rm(clone)
    return code
