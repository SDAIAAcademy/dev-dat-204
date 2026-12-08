---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/slides/day1.html"
---

# Data Quality, Contracts and Observability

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
