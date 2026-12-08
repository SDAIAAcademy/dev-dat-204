---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "1.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D1_3_rules_as_code.html"
---

# Lab 1.3 · Rules as code for the critical elements

Addition to the catalog's lab lines, formative: write rules for the critical data elements of the claims feed, run them in the pipeline, and express two of them in Pandera

Day 1 · Session 3: Rules with owners

### Goal

Write the rules for the critical data elements of the claims feed as code, each with a scope, a threshold, a severity and an owner, run them in the pipeline, and express two of them in a validation framework.

## What you need

- The course kit. The lab starts from the pipeline with two example rules, so it needs nothing from lab 1.2
- AI policy: **tutor**. Ask about SQL or Pandera syntax and about an error message; paste no rows or results from the lab into an assistant
- This lab is an addition to the entry's lab lines: formative, not graded

### Start the lab and run the two example rules 4 min

```bash
# file: terminal
uv run kit/lab.py start 1.3
uv run kit/dq.py run 1.3
uv run kit/dq.py results 1.3
```

Read `work/1.3/rules.yml`: the comment at the top lists the keys. A rule with `scope: batch` looks at the newest received day only.

### Rules for the critical elements 14 min

Add a rule for each element that a payment, an actuarial figure or a fraud score depends on: at least eight rules in all. Each names its element, dimension, owner and threshold; `invalid_when` is a SQL condition that is true for a bad row.

### Run them and read the results 5 min

```bash
# file: terminal
uv run kit/dq.py run 1.3
uv run kit/dq.py results 1.3
```

Compare each result with what your profile found over the whole table. A rule that passes on today's batch can still sit on a table full of old defects.

### Two rules in a validation framework 9 min

Fill `work/1.3/pandera_checks.py` with a schema for the currency rule and the allowed-versus-billed rule, then run it. It reads the whole table, so compare its counts with your rules over all days, not the batch.

```bash
# file: terminal
uv run kit/dq.py pandera 1.3
```

### Check the lab 3 min

```bash
# file: terminal
uv run kit/lab.py check 1.3
```

### ✱ Stretch

Change one rule's scope to `all`, run again and explain the difference in its result to your neighbour.

## Check yourself

1. Which of your rules is a count that must be zero rather than a share under a threshold, and why?
2. Why do most of your claim rules pass on today's batch although the table holds the defects you profiled?
3. Who owns the member rules, and why is it not the claims data lead?
