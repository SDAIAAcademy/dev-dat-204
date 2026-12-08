# Answer key for the labs (default data, variant A0)

The lab solutions of this course are public. This file lists what the generator plants in the
default data and the reference values of every lab, so that a trainer can debrief and a
participant can check their work after a lab. It holds no exam item, no key to the supervised
check, nothing about what the capstone's data files hold and nothing about the incidents of the
live review: those are in the trainer pack, which is not part of this repository.

## Run every solution

From the `labs` folder:

    uv run solutions/run.py            every lab, from a fresh start
    uv run solutions/run.py 2.1 3.3    some labs

It starts each lab with the default data, applies the reference files of this folder, runs
the lab's commands and compares the results with the values below. It works in
`labs/work/solutions-run` (or in the folder named by `DAT204_WS`), never in a participant's own
lab folders. The last run on the course's build machine: 13 labs, 0 mismatches, about four
minutes (machine-dependent).

## What the generator plants (labs 1.2 to 1.4, 2.3)

The generator is `labs/kit/core/gen.py`. The default data (variant A0) plants all twelve
profiling defects; a cohort's variant code plants nine of them, at other providers and with
other counts.

| Plant | Defect | Table | Dimension | A0 count |
|---|---|---|---|---|
| D1 | a claim sent twice | claims | uniqueness | 37 claim codes repeated |
| D2 | a claim for a member the platform does not hold | claims | consistency | 52 claims |
| D3 | a line whose claim does not exist | claim_lines | consistency | 18 lines |
| D4 | a claim total that differs from the sum of its lines | claims | consistency | 64 claims |
| D5 | a line amount that is not quantity times unit price | claim_lines | consistency | 41 lines |
| D6 | an allowed amount above the billed amount | claims | consistency | 29 claims |
| D7 | a service dated after the claim was submitted | claims | validity | 23 claims |
| D8 | one clinic's diagnosis codes go empty from 15 March | claims | completeness | PV-024: 1.1% before, 49.5% after |
| D9 | the currency written `sar`, or empty | claims | validity | 12 and 9 claims |
| D10 | placeholder birth years (1899, 2031) | members | validity | 17 members |
| D11 | a member held twice, with two plans | members | uniqueness | 11 members |
| D12 | claims received more than 30 days after submission | claims | timeliness | 469 claims (2.5%) |

Lab-specific plants, all on batch day 28 March unless stated:

| Plant | Lab | What happens |
|---|---|---|
| G1 | 2.1 | one hospital's new pricing table allows more than it bills (12 of 524 claims), with a few unknown members and repeated claims in the same batch |
| V1 | 2.2 | the busiest region's claims are missing on Tuesday 24 March |
| V2 | 2.2 | on Thursday 26 March the pending share jumps and four clinics' visits arrive coded as pharmacy |
| L1 | 3.3 | one pharmacy (PV-027) sends unit prices in halalas instead of riyals |
| X1 | 3.4 | three hospitals' claim lines are loaded twice after a resend |

## Reference values by lab

| Lab | Reference files | Values on the default data |
|---|---|---|
| 1.1 | `1.1/mapping.md` | the reference mapping of the eight defects; the check reports 8 of 8 |
| 1.2 | `1.2/profile.sql`, `1.2/proposals.md` | 37 repeated claims, 52 unknown members, 18 orphan lines, 29 / 23 / 469, 41 lines, 64 claims, PV-024 from 0.011 to 0.495, 17 / 11 members, 12 `sar` |
| 1.3 | `1.3/rules.yml`, `1.3/pandera_checks.py` | the run of 28 March warns on R09 and R10 only; Pandera finds 29 allowed above billed, 12 not equal to SAR, 9 empty |
| 1.4 | `1.4/scorecard.yml`, `1.4/note.md` | headline 99.59 with the reference weights (91.18 with weights of 1); R05 by provider from 15 March: PV-024, 186 rows, 50.54 |
| 2.1 | `2.1/rules.yml`, `2.1/gate.md` | warned: R09, R10, R01, R02; blocked: R03; 15 rows quarantined; no claims, core or mart table published |
| 2.2 | `2.2/rules.yml`, `2.2/note.md` | V01 (same weekday, three weeks, floor 0.85) alarms on 24 March only (0.672); V02 and V03 alarm on 26 March only |
| 2.3 | `2.3/contracts/claims_feed.odcs.yaml` | version 1.0.0 fails twice (37 repeated claim codes, 9 empty currencies); the latency clause fails: the newest batch is two days old |
| 2.4 | `2.4/compat_rules.yml`, `2.4/decision.md`, `2.4/steps.md` | with the starting rules change-b passes; with the reference rules it fails on retyped amounts and on `dx_code` becoming required; change-a passes at 1.2.0 |
| 3.1 | `3.1/pipeline.yml` | 32 events and 16 jobs, no gap |
| 3.2 | `3.2/alerts.yml` | 3 pages in 28 days, 3 of 3 incidents paged to their owner |
| 3.3 | `3.3/impact.md` | origin PV-027 on 28 March: 14 lines, median unit price 24,445.00; PV-027 payable 677,765.95 |
| 3.4 | `3.4/drill/` | 13 approved claims of the three hospitals hold about 153,953.86 of duplicated lines; R12 warns on 17 of 530 claims |

The decisions in the references of labs 2.1, 2.4, 3.3 and 3.4 name a role for each decision:
the engineer recommends, the owning team decides, a second engineer reviews a rule change, and
the data protection officer decides whether a notification is due.

## Graded labs and the cohort's variant

Labs 1.2, 2.1, 2.4, 3.3 and 3.4 are graded on the cohort's variant code. Their checkers look at
the form of the evidence only. To mark a variant, start the lab with the cohort's code and run
the reference files of this folder on it: the counts, providers and changes then come from that
variant, and a participant's evidence must match their own run. What the variant changes, lab
by lab, is in the README of the labs folder.
