---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/index.html"
---

# Data Quality, Contracts and Observability

جودة البيانات والعقود وقابلية المراقبة

AI Engineering Track · 3 teaching days + capstone day · 24 hours · Level 200

Profile the sources, gate every build on rules and versioned contracts, and trace a data incident through lineage to closure

Participants put quality controls into the synthetic claims platform of a fictional health insurer. They profile the sources, turn consumer requirements into executable rules, extend the contract basics of DEV-DAT-201 with versioning and service levels, and gate every build on them. Pipelines emit lineage and run events, which participants use to find the blast radius of a seeded incident, quarantine bad data, notify consumers and write a post-incident review. The quality programme and stewardship side is LDS-DMG-203.

**Who it is for:** Practitioners. Software, data and analytics engineers, BI developers and data modellers who move data from source systems to the people, models and agents that use it.

**Format:** Intensive: 3 teaching days and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**The health insurer.** A health insurer, described only by its role, whose claims data platform loads members, providers, claims and claim lines each day through a Dagster pipeline into DuckDB and serves actuarial reporting, provider payments and fraud analytics. Every lab works on 28 batch days of synthetic claims from a seeded generator with planted defects; members, providers and claims appear only as codes such as MB-00001 and PV-001, people only as roles, and the data is treated as sensitive because it is shaped like health data. The capstone adds the same insurer's prior-approval pipeline.

## The course

### Day 1: Measure what consumers need

Slides: https://sdaiaacademy.github.io/dev-dat-204/slides/day1.md

- **Session 1: Dimensions as checks**
  - Name the quality dimension of a described defect
  - State the check that would catch it inside the pipeline
  - Choose where the check runs and how severe a failure is
  - [Lab 1.1: Eight claims defects: dimension, check and where it runs (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_1_dimensions.html)
- **Session 2: Profiling**
  - Profile a table's columns for empty values, ranges and spellings
  - Test the keys and totals that tie two tables together
  - Find a defect that hides in one group of a column
  - [Lab 1.2: Profile four claims tables and propose rules (AI-off) (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_2_profile.html)
- **Session 3: Rules with owners**
  - Write a rule with a scope, a threshold, a severity and an owner
  - Run rules as a pipeline step and read their results
  - Express the same rule in a validation framework
  - [Lab 1.3: Rules as code for the critical elements (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_3_rules_as_code.html)
- **Session 4: Scores and trends**
  - Compute a quality score per rule and overall
  - Weight rules by what their consumers lose
  - Show a breakdown and a trend that name the worst group
  - [Lab 1.4: A scorecard and a 28-day trend that do not mislead (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D1_4_scorecard.html)

### Day 2: Gate and agree

Slides: https://sdaiaacademy.github.io/dev-dat-204/slides/day2.md

- **Session 1: Warn, block or quarantine**
  - Choose a severity and an action for each rule
  - Stop publication with a blocking check before consumers read
  - Quarantine bad rows with their source classification and no values in logs
  - [Lab 2.1: Gate a pipeline on warning and blocking rules (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_1_gates.html)
- **Session 2: Volume and distribution**
  - Compare a batch with the same weekday instead of the day before
  - Watch the share of a value for a sudden shift
  - Backtest a rule before trusting its threshold
  - [Lab 2.2: Catch a volume drop and a mix shift (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_2_anomalies.html)
- **Session 3: Contracts with service levels**
  - Split the duties of producer and consumer in a contract
  - Write service-level clauses for freshness, completeness and support
  - Test a contract against the data it describes
  - [Lab 2.3: Service-level clauses and a freshness check (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_3_service_levels.html)
- **Session 4: Versions in CI**
  - Classify a contract change as breaking or compatible
  - Move the version by the step the change needs
  - Reject a breaking change in continuous integration
  - [Lab 2.4: Version a contract and reject a breaking change (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D2_4_contract_ci.html)

### Day 3: Trace and respond

Slides: https://sdaiaacademy.github.io/dev-dat-204/slides/day3.md

- **Session 1: Lineage as run events**
  - Emit a start and a complete event from every pipeline step
  - Name datasets the same way in producers and consumers
  - Read the schema, row count and assertion facets of an event
  - [Lab 3.1: Emit lineage events from every step (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_1_lineage_events.html)
- **Session 2: Signals and routing**
  - Derive freshness, volume and schema signals from run events
  - Route each alert to the team that can fix it
  - Cut alert noise with grouping and expected behaviour
  - [Lab 3.2: Route alerts and cut the noise (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_2_alert_routing.html)
- **Session 3: Root cause through lineage**
  - Walk upstream from a symptom to the origin of a defect
  - List every downstream table and job a defect reached
  - Tell what is affected now from what will be at the next run
  - [Lab 3.3: Trace a seeded defect through lineage events (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_3_trace_defect.html)
- **Session 4: The incident**
  - Triage an incident and give a consumer a decision in writing
  - Write a consumer notice that exposes no record
  - Write a blameless review with actions owned by roles
  - [Lab 3.4: Timed incident drill with consumer notice (35 min)](https://sdaiaacademy.github.io/dev-dat-204/labs/D3_4_incident_drill.html)

### Capstone: Capstone: quality controls for the prior-approval pipeline

Slides: https://sdaiaacademy.github.io/dev-dat-204/slides/capstone.md

## Capstone

Started on the capstone day and finished as the tracked follow-up task: rules, a versioned contract, lineage and an incident runbook for a provided pipeline or an own pipeline on synthetic or anonymised data, reviewed live with an incident the assessor seeds

**What you submit:** Individual. A public GitHub repository link holding the provided prior-approval pipeline, or an own pipeline on synthetic or anonymised data, with its history kept: rules with owners, thresholds, severities and quarantine actions; an ODCS contract with service-level clauses, versioned, with breaking-change rules and a GitHub Actions workflow that has run on a pull request; lineage events from every step and consumer; and RUNBOOK.md for data incidents. At the live review the assessor seeds an incident into the participant's pipeline: 8 minutes to diagnose it from the participant's own rules, events and runbook, then 2 minutes of questions, including on code an assistant generated.

**Rubric:**

- Rules and gates: rules for the critical elements with owners, thresholds and severities; a blocking rule stops publication; bad rows land in quarantine with their classification; logs hold no personal values: 25%
- Versioned contract in CI: a valid ODCS contract with freshness, completeness and support clauses; breaking-change rules; a workflow run that rejected a breaking change and one that accepted a bumped compatible change: 20%
- Lineage and impact: every step and consumer emits run events with no gap in the graph; a worked impact list for one defect: 15%
- Runbook and responsible handling: RUNBOOK.md with triage, owners by role, a notice template that exposes no record, correction and review steps, and who decides on notification: 15%
- Live diagnosis: in 8 minutes, the origin, the affected tables and jobs, and the decision and notice for the incident the assessor seeded, answered from the participant's own tools: 25%

## Outcomes

- **LO1** Describe the data quality dimensions and match each to a check that runs inside a pipeline, given eight described defects (Awareness) Evidence: a mapping matching the reference on six of eight
- **LO2** Analyse tables with column, relationship and dependency profiling to propose rules, given four claims tables with seeded defects (Applied) Evidence: a report listing each rule, its threshold and the defect it catches
- **LO3** Implement rules with thresholds, severities and quarantine actions as pipeline gates, given an orchestrated pipeline (Applied) Evidence: a run in which one rule warns, one blocks publication and bad rows land in quarantine
- **LO4** Implement contract versioning with breaking-change rules and service-level clauses for freshness and ownership, checked in continuous integration, given an open-standard contract and two planned producer schema changes (Applied) Evidence: runs that reject the breaking change, accept the compatible one and bump the version
- **LO5** Configure lineage and run events across the pipeline and use them to list affected downstream assets, given a seeded upstream defect (Applied) Evidence: an impact list matching the reference set
- **LO6** Diagnose a data incident from alerts, lineage and logs, and lead it to closure, given a timed simulated incident and a consumer pressing for answers (Performance) Evidence: a timeline, consumer notice and blameless review

## Tools

- **Validation framework:** Great Expectations, Soda Core, Pandera
- **Data contract specification:** Open Data Contract Standard (ODCS), contract checks compiled to SQL tests
- **Lineage events:** OpenLineage with Marquez, the orchestrator's built-in lineage
- **Orchestrator and engine:** Dagster with DuckDB, Apache Airflow with PostgreSQL
- **Metrics and alerting:** Prometheus with Grafana, the orchestrator's alerting
- **Continuous integration:** GitHub Actions, GitLab CI

## Prerequisites

- DEV-DAT-201 Modern Data Engineering
- Runs and edits an orchestrated pipeline locally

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

---

SDAIA Academy · AI Engineering Track · Data Quality, Contracts and Observability

Course version 2027.1.0 · engine 1.0.0 · built 2026-12-08 · commit 899213f
