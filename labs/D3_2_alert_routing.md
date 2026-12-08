---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "3.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D3_2_alert_routing.html"
---

# Lab 3.2 · Route alerts and cut the noise

Addition to the catalog's lab lines, formative: rewrite the alert rules over 28 days of events so the three real incidents page their owners and the noise pages nobody

Day 3 · Session 2: Signals and routing

### Goal

Rewrite the alert rules over 28 days of run events so that the three real incidents page their owners and the noise pages nobody.

## What you need

- The course kit. The lab starts from a replay of 28 days of run events and the alert rules the platform team left
- `incidents.yml` lists the three incidents the on-call team confirmed afterwards, with the team that owned each
- AI policy: **tutor**. Ask about alert design; paste no events into an assistant
- This lab is an addition to the entry's lab lines: formative, not graded

### Start the lab and count the pages 4 min

```bash
# file: terminal
uv run kit/lab.py start 3.2
uv run kit/dq.py alerts 3.2
```

Every signal on every table pages the claims data lead. Count the pages and the incidents that reached their owner.

### Freshness 8 min

In `work/3.2/alerts.yml`, decide how late each table may be before a page. One table is late every week by design: give it its own allowance instead of muting it.

### Volume 7 min

Compare with the same weekday, watch the tables where a drop starts, and set how big a drop pages.

### Schema 4 min

Page on the schema changes that break a reader (`changes: breaking`), not on an added column.

### Group and route 8 min

Turn on grouping so one problem sends one page for the most upstream table, and add routes so each page goes to the team that can fix it. Run the alerts after each change.

```bash
# file: terminal
uv run kit/dq.py alerts 3.2
```

### Check the lab 4 min

```bash
# file: terminal
uv run kit/lab.py check 3.2
```

### ✱ Stretch

Add a fourth rule that would have caught one of the incidents a day earlier, and count what it costs in pages.

## Check yourself

1. How many pages did the starting rules send, and how many reached the right team?
2. Why page the claims intake team for a volume drop in the raw tables, and the platform team for a late mart?
3. What is lost if the weekly late table is simply muted?
