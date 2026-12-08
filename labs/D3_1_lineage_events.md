---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "3.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D3_1_lineage_events.html"
---

# Lab 3.1 · Emit lineage events from every step

Addition to the catalog's lab lines, formative: switch lineage on, instrument three consumer jobs and close every gap in the graph

Day 3 · Session 1: Lineage as run events

### Goal

Make every step of the pipeline and every consumer job emit OpenLineage run events, so that the events alone draw the whole graph with no gap.

## What you need

- The course kit. The lab starts from the pipeline with lineage switched off and three consumer jobs configured the way their teams left them
- AI policy: **tutor**. Ask about the OpenLineage event model; paste no events into an assistant, since they name restricted tables and carry row counts
- This lab is an addition to the entry's lab lines: formative, not graded

### Start the lab and look for events 3 min

```bash
# file: terminal
uv run kit/lab.py start 3.1
uv run kit/dq.py lineage 3.1 --check
```

### Switch lineage on and run 5 min

In `work/3.1/pipeline.yml` set `lineage.enabled` to `true`, then run. Each step sends a START and a COMPLETE (or FAIL) event to `runs/events.jsonl`.

```bash
# file: terminal
uv run kit/dq.py run 3.1
uv run kit/dq.py lineage 3.1 --events
```

### Run the consumer jobs 8 min

```bash
# file: terminal
uv run kit/dq.py consume 3.1 actuarial_monthly_pack
uv run kit/dq.py consume 3.1 provider_payment_run
uv run kit/dq.py consume 3.1 fraud_scoring_job
uv run kit/dq.py lineage 3.1 --check
```

The check lists every dataset that is read but never produced, and every job that sends nothing. Find out why for each.

### Fix the consumers 8 min

Correct the `consumers` section so every job emits and names the tables exactly as the pipeline does: the same dataset namespace and name. Run the three jobs again and check until there is no gap.

### Read one event 6 min

Open `runs/events.jsonl` and find the COMPLETE event of `core.fct_claims`. Name its required fields, then its facets: the schema, the row count, the rule results and the batch day.

### Check the lab 5 min

```bash
# file: terminal
uv run kit/dq.py lineage 3.1 --downstream raw.claims
uv run kit/lab.py check 3.1
```

### ✱ Stretch

Make one step fail on purpose (a typo in its SQL), run, and find the FAIL event and its error message facet.

## Check yourself

1. Which consumer was invisible, and which was visible but disconnected from the graph?
2. What makes two events refer to the same dataset?
3. Which facet would tell you that a table lost a column?
