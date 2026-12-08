---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/slides/day3.html"
---

# Data Quality, Contracts and Observability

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
