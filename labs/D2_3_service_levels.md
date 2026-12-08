---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "2.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D2_3_service_levels.html"
---

# Lab 2.3 · Service-level clauses and a freshness check

Addition to the catalog's lab lines, formative: extend the claims feed contract with an owner, support and service-level clauses, and test it against a feed that is two days late

Day 2 · Session 3: Contracts with service levels

### Goal

Extend the claims feed contract with an owner, a support channel and service-level clauses for freshness, notification and completeness, and test it against the warehouse, where the feed is two days late.

## What you need

- The course kit. The lab starts from contract version 1.0.0 in the Open Data Contract Standard (ODCS) v3.2.0, written as in DEV-DAT-201
- AI policy: **tutor**. Ask about ODCS fields; paste no data into an assistant. The contract file itself holds no records
- This lab is an addition to the entry's lab lines: formative, not graded

### Start the lab and test version 1.0.0 4 min

```bash
# file: terminal
uv run kit/lab.py start 2.3
uv run kit/dq.py contract 2.3 validate
uv run kit/dq.py contract 2.3 test
```

The test checks every required and unique property against the tables. Note which promises the producer already breaks.

### Owner and support 5 min

Add a `team` (the claims intake team owns the feed; the claims data platform's lead is the consumer representative, as roles) and a `support` channel for defects.

### Freshness and frequency 8 min

Under `slaProperties`, add `latency` and `frequency` on `claims.received_date`. ODCS prefers `latency` to the older word freshness. Run the test: the latency clause is measured against the newest batch.

### How fast the producer answers 5 min

Add `timeToNotify` and `timeToRepair`, with a driver. Retention is the insurer's own rule in this course, not a legal period: say so in a comment if you add it.

### Completeness as a quality rule 8 min

Add a quality rule of type `sql` on the claims table that each received day holds at least a minimum number of claims, with dimension `completeness`, and a property-level rule that no claim lacks a member.

### Version, validate and check 5 min

Move the version to 1.1.0: the changes add promises and remove none.

```bash
# file: terminal
uv run kit/dq.py contract 2.3 validate
uv run kit/dq.py contract 2.3 test
uv run kit/lab.py check 2.3
```

### ✱ Stretch

Write the message the consumer representative sends the producer about the failed latency clause, citing the clause and the support channel.

## Check yourself

1. How many days old is the newest batch, and which clause says that is too old?
2. Which two promises in version 1.0.0 did the data already break?
3. Which duties in the contract are the producer's, and which are the consumer's?
