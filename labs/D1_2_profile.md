---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "1.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D1_2_profile.html"
---

# Lab 1.2 · Profile four claims tables and propose rules (AI-off)

Without an assistant, profile the four raw claims tables in SQL and propose eight or more rules, each with its threshold, the defect it catches and its evidence (graded)

Day 1 · Session 2: Profiling

### Goal

Profile the four raw claims tables with column, relationship and dependency queries, and propose at least eight rules, each with its threshold, the defect it catches and the query that shows it.

## What you need

- The course kit. Use the cohort's variant code from your trainer in place of K7Q2; without one, leave `--variant` out
- AI policy: **off**. No assistant, no generated SQL: the profile is your own reading of the data
- Graded lab (one of five). Marked on your variant's data: `profile.sql`, `proposals.md` and the counts in them

### Start the lab and run the example 3 min

```bash
# file: terminal
uv run kit/lab.py start 1.2 --variant K7Q2
uv run kit/dq.py sql 1.2 profile.sql
```

The tables are `raw.members`, `raw.providers`, `raw.claims` and `raw.claim_lines`, loaded as text exactly as the files arrived.

### Column profiles 8 min

```bash
# file: terminal
uv run kit/dq.py profile 1.2 raw.claims
```

Profile each table: empty values, distinct counts, the smallest and largest value, the commonest values. Keep in `profile.sql` every query that shows something odd, with a comment line that names it.

### Relationship profiles 8 min

Check every key that points to another table: members of claims, claims of lines. Then compare the tables that should agree, such as a claim's billed amount and the sum of its lines.

### Dependency profiles 6 min

Group by one column and measure another: empty diagnosis codes by provider and by period, lateness by day. A share that is healthy for the table can hide one provider.

### Propose the rules 8 min

Fill `proposals.md`: one row per rule with the element, the dimension, a threshold and its scope, the defect it catches, and the query number and counts that show it. Counts only: no member or claim code in the file.

### Check the form 2 min

```bash
# file: terminal
uv run kit/lab.py check 1.2
```

The check looks at the form of the evidence only. Your trainer marks the content on your variant's data.

### ✱ Stretch

For one rule, write the threshold you would set for the newest batch and the one you would set for the whole table, and say why they differ.

## Check yourself

1. Which defect did a column profile miss that a dependency profile found?
2. For which rule is a count of zero the only acceptable value, and why is a share not enough there?
3. Which of your thresholds sits above today's rate on purpose, and what should make it fire?
