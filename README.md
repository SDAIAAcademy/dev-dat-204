<!-- academy:title -->
# Data Quality, Contracts and Observability

جودة البيانات والعقود وقابلية المراقبة

AI Engineering Track · SDAIA Academy · DEV-DAT-204 · Level 200

Profile the sources, gate every build on rules and versioned contracts, and trace a data incident through lineage to closure

Participants put quality controls into the synthetic claims platform of a fictional health insurer. They profile the sources, turn consumer requirements into executable rules, extend the contract basics of DEV-DAT-201 with versioning and service levels, and gate every build on them. Pipelines emit lineage and run events, which participants use to find the blast radius of a seeded incident, quarantine bad data, notify consumers and write a post-incident review. The quality programme and stewardship side is LDS-DMG-203.

**Format:** Intensive: 3 teaching days and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/dev-dat-204/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Describe the data quality dimensions and match each to a check that runs inside a pipeline, given eight described defects | Awareness | a mapping matching the reference on six of eight |
| LO2 | Analyse tables with column, relationship and dependency profiling to propose rules, given four claims tables with seeded defects | Applied | a report listing each rule, its threshold and the defect it catches |
| LO3 | Implement rules with thresholds, severities and quarantine actions as pipeline gates, given an orchestrated pipeline | Applied | a run in which one rule warns, one blocks publication and bad rows land in quarantine |
| LO4 | Implement contract versioning with breaking-change rules and service-level clauses for freshness and ownership, checked in continuous integration, given an open-standard contract and two planned producer schema changes | Applied | runs that reject the breaking change, accept the compatible one and bump the version |
| LO5 | Configure lineage and run events across the pipeline and use them to list affected downstream assets, given a seeded upstream defect | Applied | an impact list matching the reference set |
| LO6 | Diagnose a data incident from alerts, lineage and logs, and lead it to closure, given a timed simulated incident and a consumer pressing for answers | Performance | a timeline, consumer notice and blameless review |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | Measure what consumers need | Dimensions as checks; Profiling; Rules with owners; Scores and trends | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Gate and agree | Warn, block or quarantine; Volume and distribution; Contracts with service levels; Versions in CI | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Trace and respond | Lineage as run events; Signals and routing; Root cause through lineage; The incident | [`slides/day3.html`](slides/day3.html) |
| Capstone | Capstone: quality controls for the prior-approval pipeline |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**The health insurer.** A health insurer, described only by its role, whose claims data platform loads members, providers, claims and claim lines each day through a Dagster pipeline into DuckDB and serves actuarial reporting, provider payments and fraud analytics. Every lab works on 28 batch days of synthetic claims made by a seeded generator in `labs/kit/core/gen.py`, with planted defects; members, providers and claims appear only as codes, people only as roles. The data is synthetic but treated as sensitive, because it is shaped like health data. The slides use two other feeds of the same insurer (premium billing and the provider directory), computed by `labs/_tools/slide_examples.py`, so that the labs stay to be solved.

<!-- academy:labs -->
## Labs

Every lab is a page in `labs/`, opened from the course page and from the lab slide of its session.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Eight claims defects: dimension, check and where it runs | [`D1_1_dimensions.html`](labs/D1_1_dimensions.html) |
| 1.2 | Day 1 · Session 2 | Profile four claims tables and propose rules (AI-off) | [`D1_2_profile.html`](labs/D1_2_profile.html) |
| 1.3 | Day 1 · Session 3 | Rules as code for the critical elements | [`D1_3_rules_as_code.html`](labs/D1_3_rules_as_code.html) |
| 1.4 | Day 1 · Session 4 | A scorecard and a 28-day trend that do not mislead | [`D1_4_scorecard.html`](labs/D1_4_scorecard.html) |
| 2.1 | Day 2 · Session 1 | Gate a pipeline on warning and blocking rules | [`D2_1_gates.html`](labs/D2_1_gates.html) |
| 2.2 | Day 2 · Session 2 | Catch a volume drop and a mix shift | [`D2_2_anomalies.html`](labs/D2_2_anomalies.html) |
| 2.3 | Day 2 · Session 3 | Service-level clauses and a freshness check | [`D2_3_service_levels.html`](labs/D2_3_service_levels.html) |
| 2.4 | Day 2 · Session 4 | Version a contract and reject a breaking change | [`D2_4_contract_ci.html`](labs/D2_4_contract_ci.html) |
| 3.1 | Day 3 · Session 1 | Emit lineage events from every step | [`D3_1_lineage_events.html`](labs/D3_1_lineage_events.html) |
| 3.2 | Day 3 · Session 2 | Route alerts and cut the noise | [`D3_2_alert_routing.html`](labs/D3_2_alert_routing.html) |
| 3.3 | Day 3 · Session 3 | Trace a seeded defect through lineage events | [`D3_3_trace_defect.html`](labs/D3_3_trace_defect.html) |
| 3.4 | Day 3 · Session 4 | Timed incident drill with consumer notice | [`D3_4_incident_drill.html`](labs/D3_4_incident_drill.html) |
<!-- /academy:labs -->

## Capstone

Started on the capstone day and finished as the tracked follow-up task: rules, a versioned contract, lineage and an incident runbook for a provided pipeline or an own pipeline on synthetic or anonymised data, reviewed live with an incident the assessor seeds

**Submission:** Individual. A public GitHub repository link holding the provided prior-approval pipeline, or an own pipeline on synthetic or anonymised data, with its history kept: rules with owners, thresholds, severities and quarantine actions; an ODCS contract with service-level clauses, versioned, with breaking-change rules and a GitHub Actions workflow that has run on a pull request; lineage events from every step and consumer; and RUNBOOK.md for data incidents. At the live review the assessor seeds an incident into the participant's pipeline: 8 minutes to diagnose it from the participant's own rules, events and runbook, then 2 minutes of questions, including on code an assistant generated.

The provided pipeline is the insurer's prior-approval feed (requests, decisions, members, providers), started with `uv run kit/lab.py start capstone`; it comes with no rules, no contract and lineage off. Its data is synthetic and sits in the repository as four data files (`labs/kit/start/capstone/data/raw`), so the capstone runs from this repository alone; the trainer may instead give a cohort its own files, started with `--data <folder>` (see [`labs/README.md`](labs/README.md)). The rubric, out of 100:

| Criterion | Weight |
|---|---|
| Rules and gates: rules for the critical elements with owners, thresholds and severities; a blocking rule stops publication; bad rows land in quarantine with their classification; logs hold no personal values | 25 |
| Versioned contract in CI: a valid ODCS contract with freshness, completeness and support clauses; breaking-change rules; a workflow run that rejected a breaking change and one that accepted a bumped compatible change | 20 |
| Lineage and impact: every step and consumer emits run events with no gap in the graph; a worked impact list for one defect | 15 |
| Runbook and responsible handling: RUNBOOK.md with triage, owners by role, a notice template that exposes no record, correction and review steps, and who decides on notification | 15 |
| Live diagnosis: in 8 minutes, the origin, the affected tables and jobs, and the decision and notice for the incident the assessor seeded, answered from the participant's own tools | 25 |

## Assessment

As the catalog entry writes it:

- Supervised AI-off check: write rules and thresholds for described defects (20%)
- Graded labs (30%)
- Follow-up repository and live incident diagnosis on a five-criterion rubric (50%)

**Passing:** 70% overall and at least 60% on both the check and the follow-up review

**Authenticity:** Run logs and commit history; a live review in which the participant diagnoses an incident the assessor seeds

**Certificate:** completion with assessed work

How the course applies it (the course's own choices, not the entry's):

- The graded labs are the five lab lines of the entry: 1.2, 2.1, 2.4, 3.3 and 3.4. The course weighs them equally, 6% each; the entry gives only the 30% total, so the equal split is an assumption. No pass mark per lab is added: only the entry's passing rule applies.
- The "follow-up review" of the passing rule is read as the 50% component: the repository and the live diagnosis together, marked on the rubric above.
- Graded labs are marked on the cohort's variant code (see [`labs/README.md`](labs/README.md)); the lab solutions are public, and that file says lab by lab why a copied reference does not earn the marks.
- The supervised check takes 40 minutes at the start of the capstone day, on a paper from the trainer, with no assistant, notes or lab files.

## AI use

As the catalog entry writes it: AI-off for the supervised check and the profiling lab. AI-tutor in the other labs, including the incident drill. AI-full in the follow-up task, defended live.

The insurer's own rule for GenAI tools, taken from SDAIA's Generative AI Guidelines for Government (section 3.5, Privacy and Security) and applied by the course as its case rule: nothing classified Restricted or higher goes into a GenAI tool; only Public data does. In this course that means the participant may give an assistant the code, the rule files, the contract, the public providers table and error messages, but not rows of the members, claims, requests or decisions tables, even though they are synthetic.

## Responsible use

As the catalog entry writes it: The claims data is synthetic but shaped like health data, so participants treat it as sensitive: rules never write personal values into logs or alerts, quarantine tables inherit the source classification, and notices expose no records.

Every reference answer names who decides: the engineer recommends, the owning team decides, a second engineer reviews a rule change, and the data protection officer decides whether a notification is due.

## Time plan

The entry's hours: instruction 5, lab 7, guided self-study 5, assessment 2, capstone 5.

| Part | Minutes | How |
|---|---|---|
| Instruction | 300 | 12 sessions, 25 teaching minutes each; the slide marks add to 100 per teaching day, title, review, agenda and wrap-up included |
| Lab | 420 | 12 labs of 35 minutes |
| Guided self-study | 300 | pre-work 60 (set-up check, the case brief, the DEV-DAT-201 contract recap), after Day 1 30 (read a peer's rules), after Day 2 30 (review a peer's contract), follow-up task 180 (finish the capstone repository) |
| Assessment | 120 | supervised check 40 on the capstone day; live reviews 80 (10 minutes each, two assessors in parallel, a cohort of 16) |
| Capstone | 300 | opening 15, plan 20, rules and gates 70, stand-up 10, contract and CI 60, stand-up 10, lineage and runbook 60, practice drill in pairs 35, follow-up brief 20 |

The capstone deck's marks add to 340: the 40-minute check and the 300 capstone minutes.

## What is not public, not written yet or not run

- **Kept out of this repository** (the trainer pack, held by the Academy): the supervised check paper and its key, the marking guide for the rubric, the generator of the capstone's data files and its marking notes, the marking notes for the graded labs on variant codes, and the incidents the assessor seeds at the live review with their expected diagnoses. None of them is in this repository.
- **Not written yet:** the Arabic edition (the course is English only for now); a second form of the supervised check for a resit; an exam paper beyond the check (the entry asks for none).
- **Not run yet:** the labs on Linux and macOS (every lab was run end to end on Windows 11 only); the capstone workflow on hosted GitHub Actions (the kit runs the same workflow file locally in lab 2.4).

## Prerequisites

- DEV-DAT-201 Modern Data Engineering
- Runs and edits an orchestrated pipeline locally

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Validation framework:** Great Expectations, Soda Core, Pandera
- **Data contract specification:** Open Data Contract Standard (ODCS), contract checks compiled to SQL tests
- **Lineage events:** OpenLineage with Marquez, the orchestrator's built-in lineage
- **Orchestrator and engine:** Dagster with DuckDB, Apache Airflow with PostgreSQL
- **Metrics and alerting:** Prometheus with Grafana, the orchestrator's alerting
- **Continuous integration:** GitHub Actions, GitLab CI
<!-- /academy:tools -->

<!-- academy:sources -->
## Sources

### Contracts and lineage standards

- [Open Data Contract Standard (ODCS) v3 documentation](https://bitol-io.github.io/open-data-contract-standard/latest/)
- [ODCS: data quality](https://bitol-io.github.io/open-data-contract-standard/latest/data-quality/)
- [ODCS: service-level agreement](https://bitol-io.github.io/open-data-contract-standard/latest/service-level-agreement/)
- [ODCS releases (v3.2.0)](https://github.com/bitol-io/open-data-contract-standard/releases)
- [ODCS full example contract](https://github.com/bitol-io/open-data-contract-standard/blob/main/docs/examples/all/full-example.odcs.yaml)
- [OpenLineage: the run cycle](https://openlineage.io/docs/spec/run-cycle)
- [OpenLineage: naming conventions](https://openlineage.io/docs/spec/naming)
- [OpenLineage: facets](https://openlineage.io/docs/spec/facets/)
- [OpenLineage releases](https://github.com/OpenLineage/OpenLineage/releases)
- [Semantic Versioning 2.0.0](https://semver.org/)

### Tools

- [Dagster documentation: asset checks, including blocking downstream materialization](https://docs.dagster.io/guides/test/asset-checks)
- [Pandera documentation: DataFrame schemas](https://pandera.readthedocs.io/en/stable/dataframe_schemas.html)
- [DuckDB documentation: COMMENT ON](https://duckdb.org/docs/stable/sql/statements/comment_on)
- [Soda documentation](https://docs.soda.io/)
- [GitHub Actions documentation: workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [actions/checkout](https://github.com/actions/checkout)
- [astral-sh/setup-uv](https://github.com/astral-sh/setup-uv)

### Incident practice

- [Google SRE workbook: postmortem culture](https://sre.google/workbook/postmortem-culture/)

### National references

- [Data Management and Personal Data Protection Standards, version 1.5 (National Data Management Office, SDAIA), Data Quality domain](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataManagementPersonalDataProtectionStandards.pdf)
- [Data Sharing Policy (National Data Management Office, SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataSharingPolicyEN.pdf)
- [Personal Data Protection Law (English translation published by SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Generative Artificial Intelligence Guidelines for Government, 2025 (SDAIA), section 3.5 Privacy and Security](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)
<!-- /academy:sources -->

### National references

- NDMO Data Management and Personal Data Protection Standards (Data Quality domain), version 1.5: https://sdaia.gov.sa/en/SDAIA/about/Documents/DataManagementPersonalDataProtectionStandards.pdf. The course uses DQ.1.1 (data quality prioritization), DQ.2.1 (data quality rules development) and DQ.2.2 (data quality monitoring). The Standards apply to public entities and to business partners handling government data; the insurer in the case is neither, so it adopts them as its own rule, as the speaker notes say.
- NDMO Data Sharing Policy: https://sdaia.gov.sa/en/SDAIA/about/Documents/DataSharingPolicyEN.pdf. It governs the sharing of government entities' data; the course uses it only as a model for the duties of a producer and a consumer.
- Personal Data Protection Law (PDPL), English translation published by SDAIA: https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf. The course cites Article 17 (a correction is notified to the entities that received the data) and Article 20 (the controller notifies the competent authority of a breach, and the data subject where it would cause harm). The Arabic text is the authoritative one; the English is SDAIA's translation, and which amendment of the law it reflects was not verified.
- Generative AI Guidelines for Government (SDAIA), section 3.5 Privacy and Security: https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf. The source of the insurer's GenAI rule above.
