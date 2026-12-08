---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "2.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D2_2_anomalies.html"
---

# Lab 2.2 · Catch a volume drop and a mix shift

Addition to the catalog's lab lines, formative: write volume and distribution rules that fire on the two real problems in 28 batch days and not on the rhythm of the week

Day 2 · Session 2: Volume and distribution

### Goal

Write a volume rule and a distribution rule that fire on the two real problems in 28 batch days and stay quiet on the ordinary rhythm of the week.

## What you need

- The course kit. The lab starts from 28 loaded batch days and two first rules in `rules.yml`
- AI policy: **tutor**. Ask about medians, seasonality or thresholds; paste no counts or rows into an assistant
- This lab is an addition to the entry's lab lines: formative, not graded

### Start the lab and backtest the first rules 4 min

```bash
# file: terminal
uv run kit/lab.py start 2.2
uv run kit/dq.py anomalies 2.2
```

The backtest applies each rule to every batch day that has enough history and lists the days it would have alarmed.

### Look at the rhythm of the week 6 min

```bash
# file: terminal
uv run kit/dq.py anomalies 2.2 --explore claim_type
uv run kit/dq.py anomalies 2.2 --explore status
```

Note which days are always quiet, and which day looks unlike every other in count or in shares.

### Fix the volume rule 8 min

Change V01 so that each batch is compared with a fair baseline (`compare` and `periods`), and set a floor that catches a real drop. Backtest again.

### Watch the share that moved 8 min

Point a distribution rule at the column and value whose share jumped, with a threshold on the change against recent days. Keep or tighten the claim-type rule if you can defend it.

### Backtest until only real days alarm 4 min

```bash
# file: terminal
uv run kit/dq.py anomalies 2.2
```

### Which alarms are real 5 min

Write `work/2.2/note.md`: the alarms of the first rules, which were real and why the others were not, and what each new rule costs in alarms. Then check the lab.

```bash
# file: terminal
uv run kit/lab.py check 2.2
```

### ✱ Stretch

Lower V01's floor step by step and find the threshold at which the first false alarm returns.

## Check yourself

1. Why did comparing with the day before alarm every Friday?
2. What two things changed on the day the shares moved, and which rule sees each?
3. How many alarms in 28 days would you accept from one rule, and who decides?
