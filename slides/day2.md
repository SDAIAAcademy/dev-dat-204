---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/slides/day2.html"
---

# Data Quality, Contracts and Observability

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
