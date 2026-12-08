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

**Submission:** individual; a public GitHub repository link, with its history kept. The full submission text and the five-criterion rubric are on the course page.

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

- NDMO Data Management and Personal Data Protection Standards (Data Quality domain), version 1.5: https://sdaia.gov.sa/en/SDAIA/about/Documents/DataManagementPersonalDataProtectionStandards.pdf
- NDMO Data Sharing Policy: https://sdaia.gov.sa/en/SDAIA/about/Documents/DataSharingPolicyEN.pdf
- Personal Data Protection Law (PDPL), English translation published by SDAIA: https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf
