---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "1.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D1_4_scorecard.html"
---

# Lab 1.4 · A scorecard and a 28-day trend that do not mislead

Addition to the catalog's lab lines, formative: build a weighted scorecard with a breakdown and a trend, and write down what the headline number hides

Day 1 · Session 4: Scores and trends

### Goal

Turn rule results into a quality scorecard with weights, a breakdown and a 28-day trend, and write down what the headline number hides.

## What you need

- The course kit. The lab starts from the reference rules of lab 1.3, so it needs nothing from your own
- AI policy: **tutor**. Ask about weighting and averages; paste no results into an assistant
- This lab is an addition to the entry's lab lines: formative, not graded

### Start the lab and compute the default scorecard 4 min

```bash
# file: terminal
uv run kit/lab.py start 1.4
uv run kit/dq.py score 1.4
```

Every rule has weight 1 and its score is the average over the 28 batch days. The full scorecard is in `work/1.4/scorecard.md`.

### Find what moves the headline 6 min

Which single rule pulls the overall score down most, and did anything in the claims change because of it? Look at how a pass-or-fail rule is scored.

### Weights 6 min

In `scorecard.yml`, weight the rules by what their consumers lose when they fail, and decide what to do with a count rule. Run the score again.

### A breakdown 8 min

Add a breakdown of one rule by a column and a start day, for example a completeness rule by provider from the middle of the month. Look for a group the table-wide score hides.

### A trend 5 min

List the daily score of that rule under `trend`. Find the day it changed.

### What the headline hides 6 min

Write `work/1.4/note.md`, 40 words or more, then check the lab.

```bash
# file: terminal
uv run kit/lab.py check 1.4
```

### ✱ Stretch

Score by dimension instead of by rule (weights per dimension) and say which view a claims data lead and an actuary would each want.

## Check yourself

1. What happened to the headline when the count rule got weight 0, and was the data any better?
2. Which provider did the breakdown find, and what was its score against the table's?
3. Why is a quality score not a pass mark?
