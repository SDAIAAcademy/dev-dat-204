<!-- academy:title -->
# Data Quality, Contracts and Observability

جودة البيانات والعقود وقابلية المراقبة

AI Engineering Track · SDAIA Academy · DEV-DAT-204 · Level 200

REPLACE: one line under the title: what participants can do after the course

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
| Day 1 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day1.html`](slides/day1.html) |
| Day 2 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day2.html`](slides/day2.html) |
| Day 3 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day3.html`](slides/day3.html) |
| Capstone | Capstone project presentations |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**REPLACE: the name of the fictional organisation every lab works on.** REPLACE: two sentences on the case study and its synthetic data

<!-- academy:labs -->
## Labs

Every lab is a page in `labs/`, opened from the course page and from the lab slide of its session.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | REPLACE: what participants build in lab 1.1 | [`D1_1.html`](labs/D1_1.html) |
| 1.2 | Day 1 · Session 2 | REPLACE: what participants build in lab 1.2 | [`D1_2.html`](labs/D1_2.html) |
| 1.3 | Day 1 · Session 3 | REPLACE: what participants build in lab 1.3 | [`D1_3.html`](labs/D1_3.html) |
| 1.4 | Day 1 · Session 4 | REPLACE: what participants build in lab 1.4 | [`D1_4.html`](labs/D1_4.html) |
| 2.1 | Day 2 · Session 1 | REPLACE: what participants build in lab 2.1 | [`D2_1.html`](labs/D2_1.html) |
| 2.2 | Day 2 · Session 2 | REPLACE: what participants build in lab 2.2 | [`D2_2.html`](labs/D2_2.html) |
| 2.3 | Day 2 · Session 3 | REPLACE: what participants build in lab 2.3 | [`D2_3.html`](labs/D2_3.html) |
| 2.4 | Day 2 · Session 4 | REPLACE: what participants build in lab 2.4 | [`D2_4.html`](labs/D2_4.html) |
| 3.1 | Day 3 · Session 1 | REPLACE: what participants build in lab 3.1 | [`D3_1.html`](labs/D3_1.html) |
| 3.2 | Day 3 · Session 2 | REPLACE: what participants build in lab 3.2 | [`D3_2.html`](labs/D3_2.html) |
| 3.3 | Day 3 · Session 3 | REPLACE: what participants build in lab 3.3 | [`D3_3.html`](labs/D3_3.html) |
| 3.4 | Day 3 · Session 4 | REPLACE: what participants build in lab 3.4 | [`D3_4.html`](labs/D3_4.html) |
<!-- /academy:labs -->

## Capstone

Started on the capstone day and finished as the tracked follow-up task: rules, a versioned contract, lineage and an incident runbook for a provided pipeline or an own pipeline on synthetic or anonymised data, reviewed live with an incident the assessor seeds

**Submission:** REPLACE: what participants submit and how: a public repository link, or a shared folder for a course without code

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

- REPLACE: every source the course cites, with its address, in course.json under "sources"; this list is written from there
<!-- /academy:sources -->

### National references

- NDMO Data Management and Personal Data Protection Standards (Data Quality domain): REPLACE: the address of the official text
- NDMO Data Sharing Policy: REPLACE: the address of the official text
- Personal Data Protection Law (PDPL): REPLACE: the address of the official text
