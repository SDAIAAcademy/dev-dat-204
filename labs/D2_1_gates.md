---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "2.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D2_1_gates.html"
---

# Lab 2.1 · Gate a pipeline on warning and blocking rules

Turn the reference rules into gates on today's batch: some warn, one blocks publication, and bad rows land in quarantine with their classification (graded)

Day 2 · Session 1: Warn, block or quarantine

### Goal

Turn the reference rules into gates on today's batch: some warn, one blocks publication of the tables downstream, and bad rows go to quarantine with the classification of the table they came from.

## What you need

- The course kit and the cohort's variant code in place of K7Q2. The lab starts from yesterday's published run and the reference rules of lab 1.3, all of them warnings
- AI policy: **tutor**. Ask about write, audit, publish or about a rule's syntax; paste no rows, results or logs into an assistant
- Graded lab (one of five). Marked on your variant: the run, the quarantine tables, the logs and `gate.md`

### Start the lab and read yesterday's run 3 min

```bash
# file: terminal
uv run kit/lab.py start 2.1 --variant K7Q2
uv run kit/dq.py results 2.1
```

Yesterday (27 March) everything published. Today's files (28 March) have arrived and have not run yet.

### Choose severities and actions 8 min

In `work/2.1/rules.yml`, give each rule a `severity` (`warn` or `block`) and, where bad rows can be set aside, `action: quarantine`. Ask of each rule: who is harmed if this is published, and can the rest of the batch go on without these rows?

### Run today's batch 5 min

```bash
# file: terminal
uv run kit/dq.py run 2.1 --as-of 2026-03-28
```

Each table is written to a staging copy, audited by its rules, and published only if no blocking rule fails. A blocked table stops everything that reads it.

### Inspect the gate 8 min

```bash
# file: terminal
uv run kit/dq.py results 2.1
uv run kit/dq.py sql 2.1 "SELECT _rule, _classification, COUNT(*) AS n FROM quarantine.stg__claims GROUP BY ALL"
```

Confirm which tables did not publish and that the quarantine rows carry the source classification. Open the newest log in `work/2.1/runs/`: it must hold counts and rule names, never a member or claim code.

### Record the decisions 9 min

Fill `work/2.1/gate.md`: for each rule you changed, and any you left as a warning on purpose, the severity, the action, which consumer it protects and today's result.

### Check the form 2 min

```bash
# file: terminal
uv run kit/lab.py check 2.1
```

### ✱ Stretch

Set the blocking rule to warn, run again, and list what the provider payment run would have read today.

## Check yourself

1. Which rule did you make blocking, and which consumer does it protect?
2. Why is quarantine better than blocking for duplicates, and worse for an allowed amount above the billed amount?
3. Where would a member code have appeared if the rules wrote values into the log?
