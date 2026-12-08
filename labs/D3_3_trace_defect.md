---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "3.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D3_3_trace_defect.html"
---

# Lab 3.3 · Trace a seeded defect through lineage events

From a consumer's message, find where a seeded defect entered and list every table and job it reached, now or at the next run (graded)

Day 3 · Session 3: Root cause through lineage

### Goal

From a consumer's message about one provider, find where a seeded defect entered the platform and list every table and job it reached, with what is affected now and what will be at the next run.

## What you need

- The course kit and the cohort's variant code in place of K7Q2. The lab starts after two runs with lineage on (27 and 28 March) and the consumer jobs that have read since
- AI policy: **tutor**. Ask how to walk a graph or write a query; paste no events, rows or results into an assistant
- Graded lab (one of five). Marked on your variant: `impact.md` against the reference set for that variant

### Start the lab and read the message 3 min

```bash
# file: terminal
uv run kit/lab.py start 3.3 --variant K7Q2
```

Read `work/3.3/incident.md`. Note what the payments team saw, and what they did not say.

### Find the origin 10 min

```bash
# file: terminal
uv run kit/dq.py lineage 3.3 --upstream mart.provider_payments
uv run kit/dq.py results 3.3
```

Walk upstream from the table the payments team reads, and query each table for the provider by batch day until you find where the values first went wrong. Note which rules passed, and why.

### Walk downstream 6 min

```bash
# file: terminal
uv run kit/dq.py lineage 3.3 --downstream raw.claim_lines
```

Start from the origin you found. Every table and consumer job on the list is a candidate; some are not affected at all.

### Now, or at the next run 6 min

```bash
# file: terminal
uv run kit/dq.py lineage 3.3 --events
```

The batch column shows which run each event belongs to. A consumer that read after the run of 28 March has the defect now; one that has not read since will get it at its next run.

### Write the impact list 8 min

Fill `work/3.3/impact.md`: the origin with its evidence, then one row per table or job with how it is affected and the event or query that shows it. Counts only, no member or claim code. Add who does what next, by role.

### Check the form 2 min

```bash
# file: terminal
uv run kit/lab.py check 3.3
```

### ✱ Stretch

Propose the rule that would have caught this defect on the day it arrived, and the scope and threshold it needs.

## Check yourself

1. Why did no rule fire although the payment amount was wrong?
2. Which downstream table is not affected, and how do you know from the events?
3. Which consumer must act before its next run, and who tells it?
