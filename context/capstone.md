---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
deck: "capstone"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/slides/capstone.html"
---

# Data Quality, Contracts and Observability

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
