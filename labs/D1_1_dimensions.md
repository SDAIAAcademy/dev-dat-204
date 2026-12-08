---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "1.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D1_1_dimensions.html"
---

# Lab 1.1 · Eight claims defects: dimension, check and where it runs

Addition to the catalog's lab lines, formative: map eight defects the claims data lead wrote down to a dimension, a check, a place in the pipeline and a severity

Day 1 · Session 1: Dimensions as checks

### Goal

Name the quality dimension of eight defects the claims data lead wrote down, the check that would catch each one inside the pipeline, where that check runs and how severe it is.

## What you need

- The course kit, set up as on the setup slide. Every command below runs from the `labs` folder of the course, in PowerShell or a Unix shell
- A partner: you map the defects alone, then compare
- AI policy: **tutor**. Ask an assistant about a dimension or a check, never to fill the table; paste nothing from the lab files into it
- This lab is an addition to the entry's lab lines: formative, not graded

### Start the lab and read the defects 3 min

```bash
# file: terminal
uv run kit/lab.py start 1.1
```

Open `work/1.1/defects.md` and `work/1.1/mapping.md`. Each defect is one line of what went wrong, written by the people who saw it.

### A dimension for each defect 8 min

Write one of the six dimensions in the second column: accuracy, completeness, consistency, timeliness, validity or uniqueness. Accuracy needs a trusted reference outside the feed; a value that is merely impossible is validity.

### The check and where it runs 10 min

For each defect, write what the check compares in one line, and where it runs: ingest, staging, core, publish, or a monitor that watches runs over time. A defect that only shows across days cannot be caught by a check on one row.

### Warn, block or quarantine 6 min

Choose a severity for each: warn when a consumer can live with it today, block when publishing would do harm, quarantine when the bad rows can be set aside and the rest published.

### Compare with the reference 8 min

```bash
# file: terminal
uv run kit/lab.py check 1.1
```

The check says on how many lines your dimension matches the reference. With your partner, argue the lines where you differ: some have two defensible answers.

### ✱ Stretch

Write the checks for defects 3 and 5 as SQL conditions that are true for a bad row, the form the rules take in lab 1.3.

## Check yourself

1. Why is a service dated after its submission a validity defect, and a wrong network tier an accuracy defect?
2. Which two defects can only be seen by a monitor across runs, not by a check on the batch?
3. Which defect would you block on, and who is harmed if it is published?
