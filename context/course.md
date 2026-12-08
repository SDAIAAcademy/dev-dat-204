---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/"
---

# Data Quality, Contracts and Observability

Profile the sources, gate every build on rules and versioned contracts, and trace a data incident through lineage to closure

Participants put quality controls into the synthetic claims platform of a fictional health insurer. They profile the sources, turn consumer requirements into executable rules, extend the contract basics of DEV-DAT-201 with versioning and service levels, and gate every build on them. Pipelines emit lineage and run events, which participants use to find the blast radius of a seeded incident, quarantine bad data, notify consumers and write a post-incident review. The quality programme and stewardship side is LDS-DMG-203.

- **Audience:** Practitioners. Software, data and analytics engineers, BI developers and data modellers who move data from source systems to the people, models and agents that use it.
- **Prerequisites:** DEV-DAT-201 Modern Data Engineering; Runs and edits an orchestrated pipeline locally
- **Case study:** The health insurer: A health insurer, described only by its role, whose claims data platform loads members, providers, claims and claim lines each day through a Dagster pipeline into DuckDB and serves actuarial reporting, provider payments and fraud analytics. Every lab works on 28 batch days of synthetic claims from a seeded generator with planted defects; members, providers and claims appear only as codes such as MB-00001 and PV-001, people only as roles, and the data is treated as sensitive because it is shaped like health data. The capstone adds the same insurer's prior-approval pipeline.

## Outcomes

- LO1 (Awareness): Describe the data quality dimensions and match each to a check that runs inside a pipeline, given eight described defects
- LO2 (Applied): Analyse tables with column, relationship and dependency profiling to propose rules, given four claims tables with seeded defects
- LO3 (Applied): Implement rules with thresholds, severities and quarantine actions as pipeline gates, given an orchestrated pipeline
- LO4 (Applied): Implement contract versioning with breaking-change rules and service-level clauses for freshness and ownership, checked in continuous integration, given an open-standard contract and two planned producer schema changes
- LO5 (Applied): Configure lineage and run events across the pipeline and use them to list affected downstream assets, given a seeded upstream defect
- LO6 (Performance): Diagnose a data incident from alerts, lineage and logs, and lead it to closure, given a timed simulated incident and a consumer pressing for answers

## Day 1: Measure what consumers need

Quality dimensions as checks, profiling that finds defects, rules with owners and thresholds, and scores that do not mislead

#### [day1#title] Measure what consumers need

*SDAIA Academy · Data Quality, Contracts and Observability*

Day 1: Quality dimensions as checks, profiling that finds defects, rules with owners and thresholds, and scores that do not mislead

AI Engineering Track · 3 teaching days + capstone day · 4 sessions · 4 labs · DEV-DAT-204

#### [day1#course-at-a-glance] Three days put quality controls into one claims platform, then you build your own

*The course at a glance*

- **Day 1 · Measure.** Dimensions, profiles, rules with owners, scores that do not mislead.
- **Day 2 · Gate and agree.** Warn, block or quarantine; anomalies; contracts with service levels and versions in CI.
- **Day 3 · Trace and respond.** Lineage as run events, alerts that reach owners, a timed incident.
- **Day 4 · Capstone.** A supervised check, then the prior-approval pipeline, finished as a follow-up task.

> **Assessment.** Supervised AI-off check 20%, graded labs 30%, follow-up repository and live incident diagnosis 50%. Passing: 70% overall and at least 60% on both the check and the follow-up review.

#### [day1#the-health-insurer] An insurer's claims platform serves three consumers daily

*One case all week*

- Daily: **members, providers, claims, claim lines**
- Dagster loads them into DuckDB: staging, core, marts
- Consumers: **actuarial reporting**, **provider payments**, **fraud analytics**
- People are roles: the claims data lead, the data protection officer

- **The data.** 28 batch days of synthetic claims with planted defects. Codes only: `MB-00001`, `PV-001`, `CL-0000001`. Shaped like health data, so treated as sensitive.

> **Slide examples** come from two other feeds: **premium billing** and the **provider directory**. The claims stay yours to discover.

#### [day1#how-we-work] Rules never write personal values, and nothing from the labs goes into an assistant

*How this course works*

- **AI policy.** AI-off for the supervised check and the profiling lab. AI-tutor in the other labs, including the incident drill. AI-full in the follow-up task, defended live.
- **Responsible use.** The claims data is synthetic but shaped like health data, so participants treat it as sensitive: rules never write personal values into logs or alerts, quarantine tables inherit the source classification, and notices expose no records.

> **The insurer's own rule** (this course's): only Public data goes into a generative AI tool. Paste no rows, codes, amounts or events from a lab into an assistant.

#### [day1#setup-check] Run the kit's list command before the first lab starts

*Lab environment*

1. Install **uv**; it brings Python 3.12 and every library
2. Clone the course and sync the kit in `labs`
3. Every command runs from `labs`, in PowerShell or a Unix shell
4. Your work goes to `labs/work`, which git ignores
5. No server, no container, no model key: no lab calls a model

```bash
# file: terminal
git clone https://github.com/SDAIAAcademy/dev-dat-204
cd dev-dat-204/labs
uv sync
uv run kit/lab.py list
```

#### [day1#agenda] Measure what consumers need

*Today*

- **Session 1 · Dimensions as checks**: Each quality dimension becomes a check with a place in the pipeline and a severity
- **Session 2 · Profiling**: Column, relationship and dependency profiles show the defects a rule must catch
- **Session 3 · Rules with owners**: A rule has a scope, a threshold, a severity and an owner, and runs as a step of the pipeline
- **Session 4 · Scores and trends**: A quality score helps only with its weights, its breakdowns and its trend

### Session 1: Dimensions as checks

#### [day1#s1] Dimensions as checks

*Session 1*

- Name the quality dimension of a described defect
- State the check that would catch it inside the pipeline
- Choose where the check runs and how severe a failure is

#### [day1#quality-is-fitness] A table is good enough when its consumers can do their work with it

*What quality means here*

- **Finance collections.** Needs every invoice once, with a due date it can chase.
- **Actuarial reporting.** Needs premium per group per month, complete by the fifth day.
- **Group account managers.** Need each payment tied to the invoice it settles.

> **Start from the consumer.** The same billing feed can be fine for one consumer and harmful to another. A check exists because someone loses something when it fails.

#### [day1#six-dimensions] Each dimension asks one question a check can answer

*The six dimensions*

- **Completeness.** Is the data we need there? An invoice without its policy reference.
- **Uniqueness.** Is each record there once? An invoice issued twice.
- **Timeliness.** Is it up to date when needed? The billing file a day late.
- **Validity.** Does it fit format, type and range? A due date before the issue date.
- **Accuracy.** Does it match the real value? An amount unlike the signed premium.
- **Consistency.** Do sources agree? A payment for an invoice the feed never sent.

#### [day1#validity-or-accuracy] Validity needs only the row; accuracy needs a trusted reference outside the feed

*The pair most often confused*

| Billing defect | Dimension | What settles it |
| --- | --- | --- |
| Due date three days before issue | Validity | The row itself |
| Group code `EG-17` where the format is `EG-017` | Validity | The format rule |
| Premium unlike the signed schedule | Accuracy | The group's policy schedule |

> **What goes wrong.** Calling every wrong value "accuracy". If no outside reference is named, the check cannot be written.

#### [day1#where-checks-run] A check runs where the defect first becomes visible and before anyone reads it

*A place in the pipeline*

1. **1 · Ingest** the file arrived, on time, with the expected columns
2. **2 · Staging** types, formats, ranges, duplicates in the batch
3. **3 · Core** keys across tables, totals that must agree
4. **4 · Publish** what a consumer reads: block here, or never

> **Takeaway.** A cross-table check cannot run before both tables are loaded; a format check should not wait for the mart.

#### [day1#row-batch-runs] Some defects show in a row, some in a batch, some only across runs

*Three kinds of check*

- **On a row.** A due date before the issue date. One row is enough to see it.
- **On a batch.** The same invoice twice today. Needs the rows of the batch together.
- **Across runs.** Today's invoices are half of last Wednesday's. Needs the history: a monitor.

> **What goes wrong.** Writing a row check for something no row can show: a group that sent nothing today leaves no row to fail.

#### [day1#critical-elements-first] Write checks first for the elements a payment or a report depends on

*Where to start*

- A **critical data element** is a column whose error changes money, a figure a regulator reads, or a decision about a person
- In billing: invoice id, group code, amount, due date, policy reference
- Not critical: the free-text note an account manager adds
- Rank the data first, then check the top of the list; the NDMO standards ask for this ranking before the first assessment (DQ.1.1)

> **Ten good checks on critical elements** beat a hundred generated checks on every column.

#### [day1#check-accuracy-defect] Which of these billing defects is an accuracy defect?

*Checkpoint*

**Question:** The finance team lists four problems in February's premium billing feed.

- A. An invoice whose due date falls three days before its issue date
- B. An invoice whose amount differs from the premium in the group's signed schedule
- C. The same invoice number issued on two days
- D. A payment that points to an invoice the feed never sent

#### [day1#lab-1-1] Eight claims defects: dimension, check and where it runs

Lab 1.1 · 35 min

Addition to the catalog's lab lines, formative: map eight defects the claims data lead wrote down to a dimension, a check, a place in the pipeline and a severity

[D1_1_dimensions.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_1_dimensions.html)

- [ ] Start the lab and read the defects (3 min)
- [ ] A dimension for each defect (8 min)
- [ ] The check and where it runs (10 min)
- [ ] Warn, block or quarantine (6 min)
- [ ] Compare with the reference (8 min)
- [ ] ✱ Stretch: Write the checks for defects 3 and 5 as SQL conditions that are true for a bad row, the form the rules take in lab 1.3.

### Session 2: Profiling

#### [day1#s2] Profiling

*Session 2*

- Profile a table's columns for empty values, ranges and spellings
- Test the keys and totals that tie two tables together
- Find a defect that hides in one group of a column

#### [day1#profile-before-rules] A profile describes the data as it is; a rule says what it must be

*Before any rule*

- **Column.** Empty values, distinct counts, smallest and largest, commonest values.
- **Relationship.** Keys that point to another table; totals that must agree.
- **Dependency.** One column measured within the groups of another.

> **Each defect a profile finds** becomes a rule with a threshold, and the query that found it becomes the rule's evidence.

#### [day1#column-profile] Three counts already show two defects in the billing feed

*Column profile*

```sql
-- file: profile.sql
-- invoices: rows, distinct ids, empty references
SELECT COUNT(*)                   AS rows_,
       COUNT(DISTINCT invoice_id) AS distinct_ids,
       COUNT(*) - COUNT(policy_ref) AS no_policy_ref
FROM invoices;
```

| rows_ | distinct_ids | no_policy_ref |
| --- | --- | --- |
| 1395 | 1381 | 66 |

#### [day1#relationship-profile] A key that points nowhere is invisible to any one table alone

*Relationship profile*

```sql
-- file: profile.sql
-- payments that settle an invoice the feed never sent
SELECT COUNT(*) AS orphan_payments
FROM payments p
WHERE NOT EXISTS (SELECT 1 FROM invoices i
                  WHERE i.invoice_id = p.invoice_id);
```

**9** payments with no invoice

- Every key that points to another table: test it
- Every total that two tables both hold: compare them

#### [day1#dependency-profile] A share that looks healthy for the table can hide one group

*Dependency profile*

| Item | Value |
| --- | --- |
| Monday | 1.2% |
| Tuesday | 0.0% |
| Wednesday | 0.0% |
| Thursday | 0.8% |
| Friday | 2.6% |
| Saturday | 34.5% |
| Sunday | 0.4% |

Empty policy reference by weekday of issue. The whole table: **4.7%**.

```sql
-- file: profile.sql
SELECT dayname(issued) AS day,
  AVG(CASE WHEN policy_ref IS NULL
      THEN 1.0 ELSE 0 END) AS empty_share
FROM invoices GROUP BY 1;
```

#### [day1#table-or-batch] The whole table holds old defects; tomorrow's batch may hold none

*A defect is not yet a rule*

| Due date before issue date | Bad rows | Rows |
| --- | --- | --- |
| Whole table, 28 days | 6 | 1395 |
| Newest day only | 0 | 43 |

- A profile of the table describes the past
- A rule in the pipeline judges the **newest batch**, so its threshold is set for one day's rows
- Write down both counts: the rule's evidence and the clean-up still to do

#### [day1#defect-to-proposal] A proposed rule carries its threshold, its defect and the query that shows it

*From profile to proposal*

| Field | Billing example |
| --- | --- |
| Element, dimension | `policy_ref`, completeness |
| Threshold, scope | at most 3% empty, per batch |
| Defect it catches | a billing run that drops the reference |
| Evidence | query 3: Saturday 34.5% against under 3% |

> **Counts only.** No invoice number, group code or amount from the data in a proposal: the evidence is the query and its counts.

#### [day1#check-profile-next] The table-wide share is under the threshold. What next?

*Checkpoint*

**Question:** The provider directory's specialty code is empty on 2% of rows. The directory team set a threshold of 5%.

- A. Accept: the directory is under its threshold
- B. Lower the threshold to 1% for the whole table
- C. Delete the rows with an empty specialty
- D. Measure the empty share by source and by load date

#### [day1#lab-1-2] Profile four claims tables and propose rules (AI-off)

Lab 1.2 · 35 min

Without an assistant, profile the four raw claims tables in SQL and propose eight or more rules, each with its threshold, the defect it catches and its evidence (graded)

[D1_2_profile.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_2_profile.html)

- [ ] Start the lab and run the example (3 min)
- [ ] Column profiles (8 min)
- [ ] Relationship profiles (8 min)
- [ ] Dependency profiles (6 min)
- [ ] Propose the rules (8 min)
- [ ] Check the form (2 min)
- [ ] ✱ Stretch: For one rule, write the threshold you would set for the newest batch and the one you would set for the whole table, and say why they differ.

### Session 3: Rules with owners

#### [day1#s3] Rules with owners

*Session 3*

- Write a rule with a scope, a threshold, a severity and an owner
- Run rules as a pipeline step and read their results
- Express the same rule in a validation framework

#### [day1#anatomy-of-a-rule] A rule that can run has a scope, a threshold, a severity and an owner

*Anatomy of a rule*

- **Element and dimension:** what is checked, and the question
- **Condition:** true for a bad row
- **Scope:** the newest batch, or the whole table
- **Threshold:** the share or count that fails
- **Severity and action:** warn, block, quarantine
- **Owner:** who answers when it fails

- **NDMO DQ.2.1.** A data quality rule names, at minimum, its owner, a business description, its dimension, the attributes it validates, its metrics and an escalation threshold.

#### [day1#rule-as-code] The rule file is read by the pipeline, not by a person

*The same rule, as code*

```yaml
# file: rules.yml
- id: B2
  asset: stg.invoices
  element: due
  dimension: validity
  description: an invoice falls due on or after its issue date
  owner: billing operations
  scope: batch
  invalid_when: "due < issued"
  mustBeLessOrEqualTo: 0.002
  severity: warn
```

#### [day1#conditions-and-nulls] A condition that never matches a null passes every empty value

*Writing the condition*

| Condition | On an empty `policy_ref` |
| --- | --- |
| `policy_ref = ''` | not counted once staging has turned empty strings into nulls |
| `policy_ref NOT LIKE 'PR-%'` | null, so not counted |
| `policy_ref IS NULL OR policy_ref NOT LIKE 'PR-%'` | counted |

> **What goes wrong.** A comparison with a null is neither true nor false. Test every condition on a row you know is bad.

#### [day1#count-or-share] Some rules allow a small share; some allow no exception at all

*Two kinds of threshold*

- **A share under a threshold.** Empty policy reference at most 3% of a batch. A few rows can wait for the producer's correction.
- **A count that must be zero.** A payment booked against an unknown invoice. One is already money in the wrong place.

> **A share hides size.** 0.1% of a batch of a million rows is a thousand rows; a count says what happened.

#### [day1#one-rule-many-tools] The same rule can run in SQL, in Pandera, in Soda or in Great Expectations

*Frameworks are interchangeable*

```python
# file: billing_checks.py
import pandera.pandas as pa

schema = pa.DataFrameSchema({
    # B5: group codes are EG- and three digits
    "group_id": pa.Column(
        str, pa.Check.str_matches(r"^EG-\d{3}$"),
        nullable=False),
})
```

> **The rule is the design;** the framework is where it runs. Keep the rule's id, owner and threshold the same wherever it runs.

#### [day1#owner-who-can-fix] The owner of a rule is the role that can fix the data, not the team that runs the pipeline

*Owners*

1. **Billing operations** owns invoice rules: it issues the invoices
2. **Treasury** owns payment rules: it books the payments
3. **Data platform** owns the rules about loads: late, missing, schema

> **What goes wrong.** Every rule owned by the data platform: it receives every failure and can correct none at the source.

#### [day1#check-runnable-rule] Which rule can run as a gate as written?

*Checkpoint*

**Question:** Four drafts for payments in the billing feed.

- A. Payment points to a known invoice; batch; count 0; warn; owner treasury
- B. Payments should be linked correctly; owner: data platform
- C. invoice_id NOT IN (SELECT invoice_id FROM invoices), at most 1%
- D. Payment completeness of 99% on the monthly quality dashboard

#### [day1#lab-1-3] Rules as code for the critical elements

Lab 1.3 · 35 min

Addition to the catalog's lab lines, formative: write rules for the critical data elements of the claims feed, run them in the pipeline, and express two of them in Pandera

[D1_3_rules_as_code.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_3_rules_as_code.html)

- [ ] Start the lab and run the two example rules (4 min)
- [ ] Rules for the critical elements (14 min)
- [ ] Run them and read the results (5 min)
- [ ] Two rules in a validation framework (9 min)
- [ ] Check the lab (3 min)
- [ ] ✱ Stretch: Change one rule's scope to all, run again and explain the difference in its result to your neighbour.

### Session 4: Scores and trends

#### [day1#s4] Scores and trends

*Session 4*

- Compute a quality score per rule and overall
- Weight rules by what their consumers lose
- Show a breakdown and a trend that name the worst group

#### [day1#score-per-rule] A rule's score is the share of rows that pass it, batch by batch

*A quality score*

- **Per rule:** passing rows over rows in scope, for each batch
- **Per element or dimension:** the rules on it, combined
- **Headline:** the rules combined with weights
- Every combination is a choice someone made: write it down

> **NDMO DQ.2.2** asks for regular monitoring of quality against the defined rules; a scorecard is one way to show it.

#### [day1#headline-moves] The headline moved half a point and not one invoice changed

*The billing scorecard*

| Rule | Score | Weight |
| --- | --- | --- |
| B1 policy reference present | 95.27 | 1 |
| B2 due on or after issue | 99.57 | 1 |
| B3 payment has an invoice | 99.22 | 3 |
| Headline, equal weights | 98.02 |  |
| Headline, B3 weighted 3 | 98.50 |  |

> **What goes wrong.** Reporting the better headline as an improvement.

#### [day1#weights-from-loss] Weight a rule by what its consumers lose when it fails

*Weights*

- **Money.** A payment booked to an unknown invoice. Heavy weight.
- **A late figure.** Premium per group a day late for the actuaries. Middle weight.
- **Convenience.** An account manager's note missing. Light, or not scored.

> **Publish the weights** with the scorecard, and name who chose them. A weight of zero is a decision too: say why.

#### [day1#breakdown-and-trend] B1 is 95 for the month, and between 59 and 75 on every Saturday

*Breakdown and trend*

| Item | Value |
| --- | --- |
| Fri 20 | 88.9 |
| Sat 21 | 62.5 |
| Sun 22 | 98.3 |
| Mon 23 to Fri 27 | 100 |
| Sat 28 | 65.1 |

- A **breakdown** splits a score by a column: here the weekday
- A **trend** lists it day by day: a weekly dip, not a break
- A weekly pattern needs a fix in the Saturday run; a break needs an incident

#### [day1#score-not-pass-mark] A score shows where to look; the rules decide what passes

*What a score is for*

- A batch passes or fails **rule by rule**, at each rule's threshold
- A score of 98 can sit on a rule that should have blocked
- Report with the score: the weights, the worst group, the trend, what it hides

> **What goes wrong.** Gating a pipeline on the headline. One high-weight rule failing can be outvoted by many passing ones.

#### [day1#check-what-changed] What changed in the billing data?

*Checkpoint*

**Question:** Last week's billing headline was 98.02 with equal weights. This week's report shows 98.50 after B3 was given weight 3. The data is the same batch.

- A. Fewer payments point to unknown invoices
- B. The Saturday policy-reference gap was fixed
- C. Nothing: the same shares were combined with other weights
- D. The weighted headline measures the data more accurately

#### [day1#lab-1-4] A scorecard and a 28-day trend that do not mislead

Lab 1.4 · 35 min

Addition to the catalog's lab lines, formative: build a weighted scorecard with a breakdown and a trend, and write down what the headline number hides

[D1_4_scorecard.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_4_scorecard.html)

- [ ] Start the lab and compute the default scorecard (4 min)
- [ ] Find what moves the headline (6 min)
- [ ] Weights (6 min)
- [ ] A breakdown (8 min)
- [ ] A trend (5 min)
- [ ] What the headline hides (6 min)
- [ ] ✱ Stretch: Score by dimension instead of by rule (weights per dimension) and say which view a claims data lead and an actuary would each want.

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **Consumer first.** A dimension becomes a check when someone loses something if it fails, and the check runs where the defect first shows.
- **Profile by group.** A table-wide share hides the source, the day or the provider that is broken.
- **Scores show, rules decide.** Weights, breakdowns and trends make a score honest; gates come from rules.

#### [day1#next] Day 2: gate the pipeline and agree the contract

*Next*

Before Day 2, read a peer's rules from lab 1.3 and write two questions about their thresholds (about 30 minutes). Unfinished labs can be finished at home.

## Day 2: Gate and agree

Gates that warn, block or quarantine, anomalies across batches, contracts with service levels, and versions checked in continuous integration

#### [day2#title] Gate and agree

*SDAIA Academy · Data Quality, Contracts and Observability*

Day 2: Gates that warn, block or quarantine, anomalies across batches, contracts with service levels, and versions checked in continuous integration

AI Engineering Track · 3 teaching days + capstone day · 4 sessions · 4 labs · DEV-DAT-204

#### [day2#review-day1] Which defect can only a monitor across runs catch?

*Review of Day 1*

**Question:** Four problems in this week's provider directory load.

- A. A specialty code that is not in the specialty list
- B. Two rows for the same provider in one load
- C. Forty fewer providers than in each of the last four loads
- D. A phone extension that holds letters

#### [day2#agenda] Gate and agree

*Today*

- **Session 1 · Warn, block or quarantine**: Write, audit, publish: a failing rule warns, blocks publication or sets bad rows aside
- **Session 2 · Volume and distribution**: Volume and distribution rules compare a batch with a fair baseline, chosen by backtest
- **Session 3 · Contracts with service levels**: A contract states the producer's and the consumer's duties, with service levels a test can measure
- **Session 4 · Versions in CI**: Every contract change is classified, versioned and checked in continuous integration

### Session 1: Warn, block or quarantine

#### [day2#s1] Warn, block or quarantine

*Session 1*

- Choose a severity and an action for each rule
- Stop publication with a blocking check before consumers read
- Quarantine bad rows with their source classification and no values in logs

#### [day2#three-severities] A failing rule warns, blocks publication, or sets the bad rows aside

*Three answers to a failed rule*

- **Warn.** Publish, and tell the owner. The consumer can live with it today.
- **Block.** Publish nothing from this table or anything that reads it. Publishing would do harm.
- **Quarantine.** Move the bad rows to a quarantine table; publish the rest.

> **Ask two questions of each rule:** who is harmed if this is published, and can the rest of the batch go on without these rows?

#### [day2#write-audit-publish] Build into a staging copy, audit it, and publish only what passed

*Write, audit, publish*

1. **1 · Write** today's table into `wap.stg__invoices`
2. **2 · Audit** every rule runs as a check on the copy
3. **3 · Publish** copy to `stg.invoices`, unless a blocking check failed

```python
# file: a blocking check in Dagster (simplified)
@dg.asset_check(asset="wap_invoices", blocking=True)
def b6_currency_present():
    bad = count_bad("currency IS NULL")
    return dg.AssetCheckResult(passed=bad == 0,
                               metadata={"bad_rows": bad})
```

#### [day2#what-a-block-stops] A blocked table stops everything that reads it, and consumers keep yesterday's data

*The cost of a block*

- The published table keeps its **last good version**: consumers read yesterday, not nothing
- Every table built from it waits too, all the way to the marts
- A block is a message to people: say who decides to release, and how

> **What goes wrong.** Blocking on a defect that quarantine could set aside: a few repeated rows hold back every consumer for a day.

#### [day2#decide-by-harm] The severity follows the harm, not the size of the count

*Billing rules, decided*

| Billing rule | Decision | Because |
| --- | --- | --- |
| Policy reference present | warn | collections can wait a day |
| Payment has an invoice | quarantine | set aside, book the rest |
| Currency present on the batch | block | every amount would be wrong |

#### [day2#quarantine-table] A quarantine table keeps the rows, the rule that caught them and the source classification

*Quarantine*

```sql
-- file: quarantine.stg__payments
SELECT _rule, _classification, COUNT(*) AS n
FROM quarantine.stg__payments
GROUP BY ALL;
-- B3 | restricted | 9
```

- The rows are as sensitive as the table they came from: **same classification, same access**
- Each row says which rule and which run moved it, so it can be corrected and released

#### [day2#logs-without-values] A log says how many rows failed which rule, never which person or which value

*Run logs*

```text
# file: run log
B3 failed: payment PY-004211 for IV-900003, amount 1000.00     ✗
B3 failed: 9 of 1,159 rows (0.78%); 9 to quarantine.stg__payments   ✓
```

> **What goes wrong.** A value written to a log is copied to every place the log goes: the alert, the ticket, the chat channel. Logs are read by more people than the table.

#### [day2#check-block-or-not] What should the gate do with today's billing batch?

*Checkpoint*

**Question:** The producer changed its file layout overnight. In today's batch the currency column is empty on every invoice; every other rule passes.

- A. Warn the billing owner and publish
- B. Block publication of invoices and of the tables built from them
- C. Quarantine the rows with an empty currency and publish the rest
- D. Drop the currency column for today and publish

#### [day2#lab-2-1] Gate a pipeline on warning and blocking rules

Lab 2.1 · 35 min

Turn the reference rules into gates on today's batch: some warn, one blocks publication, and bad rows land in quarantine with their classification (graded)

[D2_1_gates.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_1_gates.html)

- [ ] Start the lab and read yesterday's run (3 min)
- [ ] Choose severities and actions (8 min)
- [ ] Run today's batch (5 min)
- [ ] Inspect the gate (8 min)
- [ ] Record the decisions (9 min)
- [ ] Check the form (2 min)
- [ ] ✱ Stretch: Set the blocking rule to warn, run again, and list what the provider payment run would have read today.

### Session 2: Volume and distribution

#### [day2#s2] Volume and distribution

*Session 2*

- Compare a batch with the same weekday instead of the day before
- Watch the share of a value for a sudden shift
- Backtest a rule before trusting its threshold

#### [day2#fair-baseline] A batch is compared with a baseline that has the same rhythm

*Volume*

- **The day before.** Simple, and wrong on every day whose rhythm differs from the day before it.
- **The same weekday.** The median of the same weekday in earlier weeks: Friday against Fridays.

> **A median** of several weeks rather than last week alone: one bad week does not move the baseline.

#### [day2#billing-volume-ratios] The day before alarms on every Friday; the same weekday alarms once

*The billing feed, last two weeks*

| Issue day | Invoices | ÷ day before | ÷ same weekday |
| --- | --- | --- | --- |
| Fri 20 Feb | 8 | 0.13 ✗ | 0.84 |
| Wed 25 Feb | 35 | 0.55 ✗ | 0.58 ✗ |
| Fri 27 Feb | 10 | 0.18 ✗ | 1.25 |

Alarms: under 0.70 of the day before; under 0.75 of the median of the same weekday in the two weeks before.

#### [day2#backtest] Backtest a rule on past batches and count the alarms it would have sent

*Before trusting a threshold*

1. Apply the rule to every past day that has enough history
2. List the days it alarms; mark the ones that were real
3. Move the threshold until the real days alarm and the others do not
4. Write down what the rule costs: alarms a month, real ones missed

#### [day2#mix-shift] The count can be normal while the mix inside it changes

*Distribution*

| Item | Value |
| --- | --- |
| Sun 22 | 0.121 |
| Mon 23 | 0.246 |
| Tue 24 | 0.078 |
| Wed 25 | 0.029 |

- Share of **adjustment** invoices by issue day
- Monday's share is 0.199 above the median of the seven days before; no other day of the two weeks is above 0.08
- A rule on the **change** in a share, not on the share itself

#### [day2#two-signals] Volume sees rows that are missing; distribution sees rows that changed

*Two signals*

- **Volume.** A run that did not finish, a source that sent nothing, a file loaded twice.
- **Distribution.** A new code from one producer, a status stuck at pending, a re-rating run.

#### [day2#seasonality] Every known rhythm left out of the baseline becomes a false alarm

*False alarms*

- **The week:** quiet Fridays and Saturdays
- **The month:** billing runs and payment days
- **The year:** public holidays, the end of the financial year
- Model the rhythm in the baseline; do not mute the rule on those days

> **What goes wrong.** Muting a rule on its noisy days, which are often the days with the most at stake.

#### [day2#check-calendar-baseline] How do you stop these alarms without losing the real ones?

*Checkpoint*

**Question:** Payments arrive in large runs on the 1st and the 15th of each month. A rule compares each day's count with the median of the seven days before and alarms above three times. It alarmed on every 1st and 15th, and on no other day.

- A. Raise the threshold to ten times
- B. Switch the rule off on the 1st and the 15th
- C. Remove the volume rule and rely on row checks
- D. Compare each run day with earlier run days of the same kind

#### [day2#lab-2-2] Catch a volume drop and a mix shift

Lab 2.2 · 35 min

Addition to the catalog's lab lines, formative: write volume and distribution rules that fire on the two real problems in 28 batch days and not on the rhythm of the week

[D2_2_anomalies.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_2_anomalies.html)

- [ ] Start the lab and backtest the first rules (4 min)
- [ ] Look at the rhythm of the week (6 min)
- [ ] Fix the volume rule (8 min)
- [ ] Watch the share that moved (8 min)
- [ ] Backtest until only real days alarm (4 min)
- [ ] Which alarms are real (5 min)
- [ ] ✱ Stretch: Lower V01's floor step by step and find the threshold at which the first false alarm returns.

### Session 3: Contracts with service levels

#### [day2#s3] Contracts with service levels

*Session 3*

- Split the duties of producer and consumer in a contract
- Write service-level clauses for freshness, completeness and support
- Test a contract against the data it describes

#### [day2#contract-recap] A data contract is the producer's written promise about a feed, in a file a test can read

*Recap from DEV-DAT-201*

```yaml
# file: provider_directory.odcs.yaml
apiVersion: v3.2.0
kind: DataContract
id: provider-directory
version: 2.3.0
schema:
  - name: providers
    properties:
      - name: provider_id
        logicalType: string
        required: true
        unique: true
```

#### [day2#duties] The producer promises the shape and the timing; the consumer promises how it reads

*Two sides*

- **Producer.** Sends the promised columns and types, on time, complete; answers defects within the agreed time; announces changes through versions.
- **Consumer.** Reads only what is promised; reports defects through the support channel; tests its own use; moves when a version is retired.

> **A model, not a rule here.** The NDMO Data Sharing Policy asks that a data request state its format, accuracy and level of detail, and agree how shared data is updated.

#### [day2#sla-clauses] Each clause names a property, a value, the element it is measured on, and why

*Service-level clauses*

```yaml
# file: provider_directory.odcs.yaml
slaProperties:
  - property: latency
    value: 7
    unit: d
    element: providers.updated_date
    driver: operational
  - property: timeToNotify
    value: 1
    unit: d
    driver: operational
```

- **latency** (ODCS prefers it to the older word freshness), **frequency**, **timeToNotify**, **timeToRepair**, **retention**

#### [day2#completeness-clause] A quality rule in the contract is a promise the producer can be tested on

*Completeness in the contract*

```yaml
# file: provider_directory.odcs.yaml
quality:
  - id: weekly_load_rows
    type: sql
    dimension: completeness
    query: SELECT COUNT(*) FROM {object}
    mustBeGreaterOrEqualTo: 1800
    severity: error
```

#### [day2#test-the-contract] A contract is worth what its test finds in the warehouse today

*Test it against the data*

| Clause | Promise | Found |
| --- | --- | --- |
| provider_id unique | no repeats | pass |
| specialty required | never empty | pass |
| latency | at most 7 days | newest load 10 days old |

> **A failed clause is the producer's to fix** and the consumer's to report, through the support channel the contract names.

#### [day2#check-whose-move] The latency clause fails. Whose move is it?

*Checkpoint*

**Question:** The directory contract promises a latency of 7 days. The newest load is 10 days old. The contract names the directory team as owner and a ticket queue for support.

- A. The consumers report it in the ticket queue; the directory team must deliver
- B. The platform team reloads the directory until it is fresh
- C. Nobody: latency is a target, not a promise
- D. The platform team edits the clause to 14 days

#### [day2#lab-2-3] Service-level clauses and a freshness check

Lab 2.3 · 35 min

Addition to the catalog's lab lines, formative: extend the claims feed contract with an owner, support and service-level clauses, and test it against a feed that is two days late

[D2_3_service_levels.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_3_service_levels.html)

- [ ] Start the lab and test version 1.0.0 (4 min)
- [ ] Owner and support (5 min)
- [ ] Freshness and frequency (8 min)
- [ ] How fast the producer answers (5 min)
- [ ] Completeness as a quality rule (8 min)
- [ ] Version, validate and check (5 min)
- [ ] ✱ Stretch: Write the message the consumer representative sends the producer about the failed latency clause, citing the clause and the support channel.

### Session 4: Versions in CI

#### [day2#s4] Versions in CI

*Session 4*

- Classify a contract change as breaking or compatible
- Move the version by the step the change needs
- Reject a breaking change in continuous integration

#### [day2#semver-for-data] The version step tells every consumer whether it must change

*Semantic versions for data*

| Step | When | Directory example |
| --- | --- | --- |
| **Major** 3.0.0 | a consumer can break | a column removed |
| **Minor** 2.4.0 | new and optional | a new optional column |
| **Patch** 2.3.1 | nothing a reader sees | a description reworded |

#### [day2#what-breaks] A change is breaking if a consumer's query, load or plan fails without the consumer changing anything

*Breaking or compatible*

- **Breaking, for the directory.** A column removed. A latency loosened from 7 to 14 days: the consumer's weekly plan now fails.
- **Compatible.** An optional column added. A latency tightened. A new quality rule the data already meets.

> **What goes wrong.** Counting only removals as breaking. Many changes keep every column and still break a reader.

#### [day2#directory-diff] The directory's version 2.4.0 needs a major step

*A change, classified*

```text
# file: contract check
breaking   property_removed         providers.phone_ext
compatible property_added_optional  providers.accepts_new_members
breaking   sla_loosened             latency
needs major; got minor
```

- The check compares the contract on the branch with the one on main
- Every change gets a kind; the rules file says which kinds are breaking
- The highest class decides the step the version needs

#### [day2#contract-ci] Every pull request on the contract runs the same check

*In continuous integration*

```yaml
# file: .github/workflows/contract.yml
on:
  pull_request:
    paths: ["contracts/**"]
jobs:
  contract:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10
      - run: uv run ci/contract_check.py ci ...
```

#### [day2#rules-belong-to-consumers] The rules of compatibility live on main and are reviewed by the consumers' side

*Who decides what breaks*

- A producer that edits the rules in its own branch can approve its own break
- A new version number does not make a breaking change acceptable
- A safe break: add the new field, let consumers move, then retire the old one in a major version

> **Segregation of duties.** The producer proposes, the check classifies, a consumer representative approves.

#### [day2#check-version-step] The directory team renames a column. What should it do?

*Checkpoint*

**Question:** The producer renames `phone_ext` to `phone_extension` and moves the contract from 2.4.0 to 2.5.0. The check fails.

- A. Override the check: a rename is cosmetic
- B. Call it a patch, 2.4.1: the data is the same
- C. Add the new column beside the old one, then retire the old one later in a major version
- D. Remove property_removed from the rules file in the same pull request

#### [day2#lab-2-4] Version a contract and reject a breaking change

Lab 2.4 · 35 min

Make the contract workflow reject the producer's breaking change and accept the compatible one once its version is bumped (graded)

[D2_4_contract_ci.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_4_contract_ci.html)

- [ ] Start the lab and read the history (4 min)
- [ ] Run the workflow on both branches (5 min)
- [ ] Decide what breaks a consumer (8 min)
- [ ] Bump the compatible change (6 min)
- [ ] Reject the breaking change (4 min)
- [ ] Write the decisions (6 min)
- [ ] Check the form (2 min)
- [ ] ✱ Stretch: Write the first step of the producer's safe version of change-b on a new branch, and show that the workflow accepts it.

#### [day2#wrap-up] Three things to keep

*Day 2 · wrap-up*

- **Gates by harm.** Warn, block or quarantine by who is harmed; logs carry counts, quarantine keeps the classification.
- **Fair baselines.** Compare like with like and backtest the threshold before anyone is paged.
- **Contracts that move.** Service levels a test can measure, and every change classified and versioned in CI.

#### [day2#next] Day 3: trace a defect and lead an incident

*Next*

Before Day 3, review a peer's contract from lab 2.3: one clause you would tighten and one you would question (about 30 minutes).

## Day 3: Trace and respond

Lineage emitted by every run, signals and alert routing, root cause and blast radius, and a data incident led to closure

#### [day3#title] Trace and respond

*SDAIA Academy · Data Quality, Contracts and Observability*

Day 3: Lineage emitted by every run, signals and alert routing, root cause and blast radius, and a data incident led to closure

AI Engineering Track · 3 teaching days + capstone day · 4 sessions · 4 labs · DEV-DAT-204

#### [day3#review-day2] Which rule sees this first?

*Review of Day 2*

**Question:** Today's billing batch has its usual number of invoices. The share of invoices in a currency other than SAR rose from 0 on every earlier day to 0.15.

- A. A volume rule against the same weekday
- B. The contract's latency clause
- C. A uniqueness rule on the invoice number
- D. A distribution rule on the share of each currency

#### [day3#agenda] Trace and respond

*Today*

- **Session 1 · Lineage as run events**: Every run emits start and complete events whose inputs and outputs draw the graph
- **Session 2 · Signals and routing**: Freshness, volume and schema signals come from the events; each alert goes to the team that can act
- **Session 3 · Root cause through lineage**: Walk upstream to the origin, then downstream to everything the defect reached
- **Session 4 · The incident**: Triage, decide with the owners, notify without records, correct, and review without blame

### Session 1: Lineage as run events

#### [day3#s1] Lineage as run events

*Session 1*

- Emit a start and a complete event from every pipeline step
- Name datasets the same way in producers and consumers
- Read the schema, row count and assertion facets of an event

#### [day3#lineage-from-runs] Lineage drawn from what actually ran is a map you can trust during an incident

*Where lineage comes from*

1. **START** a step begins: its job, its run id
2. **COMPLETE** what it read and what it wrote, with facts about each
3. **or FAIL** with the error, and nothing written

> **The graph is the union of the events.** A diagram on a wiki shows what someone meant; events show what ran, last night.

#### [day3#run-event] An event names the run, the job, what it read and what it wrote

*One run event*

```json
// file: a COMPLETE event of the billing pipeline (trimmed)
{"eventType": "COMPLETE",
 "eventTime": "2026-02-25T03:12:40Z",
 "run": {"runId": "0c6e…"},
 "job": {"namespace": "billing-platform", "name": "stg.invoices"},
 "inputs":  [{"namespace": "duckdb://billing-warehouse",
              "name": "raw.invoices"}],
 "outputs": [{"namespace": "duckdb://billing-warehouse",
              "name": "stg.invoices"}],
 "producer": "…", "schemaURL": "…/2-0-2/OpenLineage.json#/$defs/RunEvent"}
```

#### [day3#same-name-same-node] Two events refer to one dataset only if both the namespace and the name match

*Naming*

| Who | Namespace | Name |
| --- | --- | --- |
| Pipeline writes | `duckdb://billing-warehouse` | `stg.invoices` |
| Treasury job reads | `duckdb://billing` | `stg.invoices` |

> **What goes wrong.** One table, two names, two nodes: the treasury job hangs off the graph, and an impact list built from it never reaches treasury.

#### [day3#facets] Facets carry the facts an investigation needs, attached to the event

*Facets*

| Facet | Tells you |
| --- | --- |
| `schema` | the columns and types written: a lost or retyped column |
| `outputStatistics` | the row count written: a short or doubled batch |
| `dataQualityAssertions` | which rules passed or failed on the output |
| `nominalTime` | which batch day the run was for |
| `errorMessage` | why a FAIL event failed |

#### [day3#consumers-emit] A consumer job that sends no events is invisible to every impact list

*Consumers too*

- **Silent.** The treasury collection job reads the mart and sends nothing. No graph will ever list it as affected.
- **Instrumented.** The same job sends START and COMPLETE with the mart as its input. It shows on every walk downstream.

> **Ask each consuming team** to emit from its jobs, with the platform's namespace and names. The graph is only as complete as its least instrumented reader.

#### [day3#gap-check] Two queries over the events find every gap

*Checking the graph*

1. Datasets that are **read but never written** by any event: a naming mismatch, or a producer outside the graph
2. Jobs known to exist that **sent no event** in the period: a silent consumer
3. Run both after every change to the pipeline or a consumer

#### [day3#check-namespace] What does the lineage graph show for this job?

*Checkpoint*

**Question:** The pipeline writes `stg.invoices` in namespace `duckdb://billing-warehouse`. The treasury job reads it and sends events naming `stg.invoices` in namespace `postgres://treasury`.

- A. The treasury job connected to stg.invoices
- B. A read of a dataset nobody writes, hanging off the graph
- C. Nothing: the treasury job is invisible
- D. An error from the lineage store

#### [day3#lab-3-1] Emit lineage events from every step

Lab 3.1 · 35 min

Addition to the catalog's lab lines, formative: switch lineage on, instrument three consumer jobs and close every gap in the graph

[D3_1_lineage_events.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_1_lineage_events.html)

- [ ] Start the lab and look for events (3 min)
- [ ] Switch lineage on and run (5 min)
- [ ] Run the consumer jobs (8 min)
- [ ] Fix the consumers (8 min)
- [ ] Read one event (6 min)
- [ ] Check the lab (5 min)
- [ ] ✱ Stretch: Make one step fail on purpose (a typo in its SQL), run, and find the FAIL event and its error message facet.

### Session 2: Signals and routing

#### [day3#s2] Signals and routing

*Session 2*

- Derive freshness, volume and schema signals from run events
- Route each alert to the team that can fix it
- Cut alert noise with grouping and expected behaviour

#### [day3#signals-from-events] Freshness, volume and schema signals come from the run events themselves

*Signals*

- **Freshness.** Time since the last COMPLETE event that wrote the table, against its allowance.
- **Volume.** The row count facet against the same weekday's baseline.
- **Schema.** The schema facet against the previous run's: columns lost, retyped or added.

> **No second instrument.** The events that draw the graph also feed the alerts, so an alert always names a dataset that exists in the graph.

#### [day3#schema-signals] Page on schema changes that break a reader, not on every change

*Schema*

| Change in the schema facet | Page? |
| --- | --- |
| a column added | no: readers carry on |
| a column removed or renamed | yes: queries naming it fail |
| a column retyped | yes: loads and sums can fail |

#### [day3#route-to-owner] Each alert goes to the team that can fix the cause

*Routing*

1. **Raw tables** late or short: the producer's intake team
2. **Staging to marts** late, failed, retyped: the data platform
3. **Consumer jobs** failed reads: the consuming team

> **What goes wrong.** Every alert to one person. They forward most of them, slowly, and the owner hears last.

#### [day3#group-upstream] Group the signals of one problem and page for the most upstream table

*One problem, one page*

- A late raw table makes every table built from it late too
- Without grouping: one page per table, all for the same cause
- With grouping: one page, for the table where the problem starts, to its owner
- The lineage graph says which table is upstream of which

#### [day3#alert-fatigue] Every page someone cannot act on teaches them to ignore the next one

*Fatigue*

- Count the pages a rule set would have sent over past weeks, and how many were real
- A table that is late by design gets **its own allowance**, not a mute
- A page that needs no action today is a report, not a page

> **What goes wrong.** Muting a noisy table. The day it is really late, nobody hears.

#### [day3#alert-rules-as-code] The alert rules are a reviewed file, like the quality rules and the contract

*Alert rules as code*

```yaml
# file: billing alerts.yml
freshness:
  default_hours: 2
  tables: {mart.premium_by_group: 744}
volume: {tables: [raw.invoices], compare: same_weekday}
schema: {changes: breaking}
grouping: upstream
routes:
  - {tables: [raw.invoices, raw.payments], team: billing operations}
  - {schemas: [stg, core, mart], team: data platform}
```

#### [day3#check-grouped-page] Who is paged, and how many times?

*Checkpoint*

**Question:** The invoices file arrives five hours late. Freshness signals fire on raw.invoices, stg.invoices, core.group_premium and mart.premium_by_group. Grouping is upstream; raw tables route to billing operations, the rest to the data platform.

- A. One page, to billing operations, for raw.invoices
- B. Four pages, all to the data platform
- C. One page, to the data platform, for the mart
- D. Four pages, each to the owner of its table

#### [day3#lab-3-2] Route alerts and cut the noise

Lab 3.2 · 35 min

Addition to the catalog's lab lines, formative: rewrite the alert rules over 28 days of events so the three real incidents page their owners and the noise pages nobody

[D3_2_alert_routing.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_2_alert_routing.html)

- [ ] Start the lab and count the pages (4 min)
- [ ] Freshness (8 min)
- [ ] Volume (7 min)
- [ ] Schema (4 min)
- [ ] Group and route (8 min)
- [ ] Check the lab (4 min)
- [ ] ✱ Stretch: Add a fourth rule that would have caught one of the incidents a day earlier, and count what it costs in pages.

### Session 3: Root cause through lineage

#### [day3#s3] Root cause through lineage

*Session 3*

- Walk upstream from a symptom to the origin of a defect
- List every downstream table and job a defect reached
- Tell what is affected now from what will be at the next run

#### [day3#symptom-to-origin] Start from the table the consumer reads and walk upstream until the values first go wrong

*Upstream*

1. Take the consumer's table and the group they mention
2. List its upstream tables from the events
3. Query each, by batch day, for that group
4. The origin is the first table, and the first batch, where the values are wrong

#### [day3#why-rules-passed] A defect that keeps every row consistent passes every rule written for consistency

*Why no rule fired*

- **The rules said.** Due date on or after issue date: pass. Amount equals the sum of lines: pass. Group exists: pass.
- **The defect.** The billing run used next year's calendar for one group: every due date a year late, every row consistent.

> **Note what passed, and why.** It is the start of the new rule the review will propose.

#### [day3#walk-downstream] From the origin, list every table and job the defect can reach, then check each one

*Downstream*

- The events give the candidates: everything downstream of the origin
- A candidate is affected only if it reads the defective rows or columns
- A table in the same schema, built from other tables, is not downstream at all

> **What goes wrong.** Listing every table near the origin. An impact list that cries wolf sends consumers chasing a defect they do not have.

#### [day3#now-or-next-run] The order of the events says who already has the defect and who will get it

*Now, or at the next run*

| Event | Job | Batch |
| --- | --- | --- |
| COMPLETE | stg.invoices | 24 Feb, defective |
| COMPLETE | treasury_collections | reads after it: has it now |
| COMPLETE | actuarial_premium | last read 23 Feb: gets it at its next run |

> **"Next run" is the one to act on first:** that consumer can still be stopped.

#### [day3#impact-list] An impact list gives the origin with its evidence, then every table and job with how it is affected

*The impact list*

| Table or job | Affected | Evidence |
| --- | --- | --- |
| raw.invoices | now | the origin: query by batch day |
| treasury_collections | now | read after the 24 Feb run |
| actuarial_premium | next run | last read before it |
| mart.group_contacts | not affected | reads the group register only |

#### [day3#run-ids] The run id ties an event to its logs, its rule results and its quarantine rows

*Run ids*

- The same run id is in the events, the run log and the `_run` column of quarantine
- One id answers: which run, which rules, which rows set aside

#### [day3#check-now-or-next] Who has the defect now?

*Checkpoint*

**Question:** The run of 27 February published a defective `stg.payments`. Afterwards the treasury job read it. The actuarial job last read it on 26 February and runs again on the first of the month.

- A. Both jobs have it now
- B. Neither: the defect is only in staging
- C. Treasury now; actuarial at its next run
- D. Actuarial now; treasury at its next run

#### [day3#lab-3-3] Trace a seeded defect through lineage events

Lab 3.3 · 35 min

From a consumer's message, find where a seeded defect entered and list every table and job it reached, now or at the next run (graded)

[D3_3_trace_defect.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_3_trace_defect.html)

- [ ] Start the lab and read the message (3 min)
- [ ] Find the origin (10 min)
- [ ] Walk downstream (6 min)
- [ ] Now, or at the next run (6 min)
- [ ] Write the impact list (8 min)
- [ ] Check the form (2 min)
- [ ] ✱ Stretch: Propose the rule that would have caught this defect on the day it arrived, and the scope and threshold it needs.

### Session 4: The incident

#### [day3#s4] The incident

*Session 4*

- Triage an incident and give a consumer a decision in writing
- Write a consumer notice that exposes no record
- Write a blameless review with actions owned by roles

#### [day3#triage] Triage sets the severity from the harm and the spread, then names who leads

*The first minutes*

1. **Acknowledge** the alert or the message, and say who leads
2. **Scope:** which tables, which batch days, which consumers, now or next run
3. **Severity** from what consumers would do with the bad data today
4. **Tell** the consumers what is known, and when the next update comes

#### [day3#who-decides] The incident lead recommends; each owner decides what is theirs

*Segregation of duties*

| Decision in a billing incident | Who decides |
| --- | --- |
| Hold today's collection run | treasury, on the lead's written recommendation |
| Correct and resend the file | billing operations, the producer |
| Change a rule or its threshold | the rule owner, reviewed by a second engineer |
| Whether a notification is due | the data protection officer, on the evidence |

#### [day3#consumer-notice] A consumer notice says what is affected and what to do, and exposes no record

*The notice*

- **Billing data incident, update 1.** Invoices issued on 24 February for one employer group carry due dates a year late in `raw.invoices` and every table built from it. Treasury: today's collection run reads them; a hold is recommended. Actuarial: do not run the premium job until the correction. Next update within two hours.

> **Never in a notice:** invoice numbers, amounts per row, member or claim codes, names. The notice travels further than the data.

#### [day3#corrections] Correct at the source, rerun the affected batch days, and show the consumers the result

*Corrections and backfills*

1. **1 · Producer** resends the corrected file
2. **2 · Platform** reruns the affected batch days through the gates
3. **3 · Evidence** counts that reconcile, rules that pass

> **PDPL Article 17:** when personal data is corrected, the controller notifies the entities it was transferred to and makes the correction available to them.

#### [day3#blameless-review] A blameless review asks how the system let it happen, and ends in owned actions

*After the incident*

- Summary, impact, timeline, root cause, what went well, what to change
- Actions with an owner (a role) and a due duration: "rule owner, within one week"
- Names of people are left out; decisions are described by role

> **"The engineer forgot"** is not a root cause. "Nothing checked due dates against the group's terms" is.

#### [day3#check-notice-sentence] Which sentence belongs in the notice?

*Checkpoint*

**Question:** You lead a billing data incident and write the first notice to the consumers of the feed.

- A. Invoice IV-004211 of group EG-017 was issued twice
- B. Invoices of 25 February are incomplete in stg.invoices and every table built from it; next update within two hours
- C. The engineer on duty forgot to rerun the job
- D. All billing data from this week is unreliable until the platform team sends further notice

#### [day3#lab-3-4] Timed incident drill with consumer notice

Lab 3.4 · 35 min

Lead a timed incident from the first alert to a written decision, a consumer notice and a blameless review (graded)

[D3_4_incident_drill.html](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_4_incident_drill.html)

- [ ] Start the lab and the drill (2 min)
- [ ] Run the incident (22 min)
- [ ] Write the review (9 min)
- [ ] Check the form (2 min)
- [ ] ✱ Stretch: Write the correction you would run after the producer resends the file, and how you would show the consumers that the corrected tables are right.

#### [day3#wrap-up] Three things to keep

*Day 3 · wrap-up*

- **Events are the map.** Every step and every consumer emits, under one naming, or the graph has holes.
- **Pages reach owners.** Group to the upstream table, route to the team that can fix it, backtest the noise.
- **Lead, do not decide.** Recommend in writing, notify without records, review without blame.

#### [day3#next] The capstone day: a supervised check, then your own pipeline's controls

*Next*

The day opens with the supervised AI-off check. Bring the kit set up and a GitHub account for the follow-up repository.

## Capstone: Capstone: quality controls for the prior-approval pipeline

A supervised check, then rules, a versioned contract, lineage and a runbook; reviewed after the follow-up task with an incident the assessor seeds: 8 minutes to diagnose, 2 minutes of questions

#### [capstone#title] Capstone: quality controls for the prior-approval pipeline

*SDAIA Academy · Data Quality, Contracts and Observability*

Capstone: A supervised check, then rules, a versioned contract, lineage and a runbook; reviewed after the follow-up task with an incident the assessor seeds: 8 minutes to diagnose, 2 minutes of questions

AI Engineering Track · 3 teaching days + capstone day · 8 min talk and demo · 2 min Q&A · DEV-DAT-204

#### [capstone#agenda] A supervised check, then three builds on the prior-approval pipeline

*Capstone day*

- **Supervised check**: rules and thresholds for described defects, AI-off
- **Opening and plan**: the pipeline, the submission, the rubric
- **Builds 1 and 2 · Rules and gates, contract and CI**: each followed by a stand-up
- **Build 3 · Lineage and runbook**: then a practice drill in pairs
- **The follow-up task**: what to finish, and the live review

#### [capstone#supervised-check] Rules and thresholds for described defects

*Supervised check · 20% · AI-off*

Paper from the trainer. No assistant, no notes, no lab files. Write each rule with its element, dimension, condition, threshold, severity and owner.

#### [capstone#the-pipeline] The insurer's prior-approval pipeline arrives with no rules, no contract, no lineage and no runbook

*The capstone pipeline*

- Feeds: **members, providers, requests, decisions**
- Consumers: the utilisation review report and the provider statement extract
- The feeds hold defects of their own: finding them is part of the work
- Or an own pipeline on synthetic or anonymised data

```bash
# file: terminal
uv run kit/lab.py start capstone
uv run kit/dq.py run capstone
```

#### [capstone#what-you-submit] One public repository, with its history, holds four pieces of work

*The submission*

- **Rules and gates.** Owners, thresholds, severities, quarantine with classification, logs without values.
- **A versioned contract in CI.** ODCS with service levels, breaking-change rules, a workflow that has run on a pull request.
- **Lineage.** Run events from every step and consumer, no gap in the graph.
- **RUNBOOK.md.** Triage, owners by role, a notice template without records, corrections, review, who decides on notification.

#### [capstone#rubric] Five criteria, and a quarter of the marks for the live diagnosis

*How the capstone is scored*

| Item | Value |
| --- | --- |
| Rules and gates | 25% |
| Versioned contract in CI | 20% |
| Lineage and impact | 15% |
| Runbook and responsible handling | 15% |
| Live diagnosis | 25% |

> **The capstone and its live review are 50% of the course mark.** Passing asks for at least 60% on the follow-up review.

#### [capstone#ai-and-evidence] An assistant may help in the follow-up task, and you defend every line live

*AI policy and authenticity*

- **AI policy:** AI-off for the supervised check and the profiling lab. AI-tutor in the other labs, including the incident drill. AI-full in the follow-up task, defended live.
- **Authenticity:** run logs and commit history; a live review in which the participant diagnoses an incident the assessor seeds
- Only the synthetic pipeline's code goes into an assistant: no data, no events, no logs

#### [capstone#plan] Profile the feeds and list the critical elements

*Plan*

Run the pipeline, profile the four feeds, and write the five elements each consumer depends on most.

#### [capstone#build-rules] Rules with owners, a blocking rule, quarantine

*Build 1 · Rules and gates*

Done when one run shows a warning, a block that stopped publication, and rows in quarantine with their classification.

#### [capstone#standup-1] One rule you are proud of, one you are unsure of

*Stand-up*

#### [capstone#build-contract] A contract with service levels, versioned, checked on every pull request

*Build 2 · Contract and CI*

Push to your public repository, open a pull request with a breaking change, and keep the failed run.

#### [capstone#standup-2] Which change did your workflow reject, and why?

*Stand-up*

#### [capstone#build-lineage] Events from every step and consumer, and a runbook a stranger could follow

*Build 3 · Lineage and runbook*

Done when the lineage check finds no gap and the runbook names who decides each decision.

#### [capstone#practice-drill] Your partner changes your newest batch; you find what happened from your own controls

*Practice drill in pairs*

```bash
# file: terminal
uv run kit/dq.py inject capstone kit/scenarios/practice.yml
uv run kit/dq.py run capstone
git -C work/capstone restore data/raw
uv run kit/dq.py run capstone
```

##### Diagnose

##### Questions

#### [capstone#follow-up-brief] About three more hours of work, then a ten-minute live review

*The follow-up task*

- Finish the four pieces in your repository; keep committing as you work
- Submit the public repository link by the date your trainer gives
- At the review the assessor seeds an incident into **your** pipeline: 8 minutes to diagnose it from your rules, events and runbook, then 2 minutes of questions

#### [capstone#running-order] Who is reviewed when

*Live review*

| # | Participant | Repository |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#now-reviewing] Diagnose

*Live review*

##### Questions

#### [capstone#review] What the capstone day showed

*Trainer review*

- **Strongest patterns.** What several pipelines got right.
- **Common gaps.** What most will fix in the follow-up task.
- **One surprise.** Something nobody expected.

#### [capstone#what-next] Keep going

*After the course*

- **Your repository stays yours:** keep the rules, the contract and the runbook working as the pipeline changes
- **Next Academy course:** DEV-DAT-303 Data Platform Operations: Reliability, Security and Cost

#### [capstone#thanks] Thank you

*SDAIA Academy*

Data Quality, Contracts and Observability
