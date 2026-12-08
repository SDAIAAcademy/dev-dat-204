# The labs of DEV-DAT-204

Every lab is a page (`D1_1_dimensions.html` to `D3_4_incident_drill.html`) and runs on the
course kit in `kit/`: a Dagster pipeline over DuckDB, with quality rules, gates, contracts,
lineage events, alerts and an incident drill, all on synthetic data made by a seeded generator.
No lab calls a language model, needs a server, a container, an account or a download beyond
the Python packages.

## Set up

Install [uv](https://docs.astral.sh/uv/), then from the course folder:

    cd labs
    uv sync
    uv run kit/lab.py list

uv installs Python 3.12 and the packages pinned in `uv.lock` (Dagster 1.13, DuckDB 2.0,
Pandera 0.36, pandas, PyYAML). Every command on the lab pages runs from this `labs` folder, as
typed, in Windows PowerShell or in a Unix shell. Labs 2.4 and the capstone also need git.

On Windows, keep the course folder on a short path (for example `C:\courses\dev-dat-204`):
git cannot write a file whose full path passes 260 characters unless long paths are switched
on, and the lab folders of 2.4 and the capstone are git repositories.

## Where your work goes

`uv run kit/lab.py start <lab>` makes the lab's folder under `labs/work/` (git ignores it) from
a supplied state, so no lab depends on an earlier one. Set the environment variable `DAT204_WS`
to a folder to work somewhere else. `start` refuses to overwrite a lab folder you already
have; `--discard` replaces it.

## Variant codes

`--variant <code>` gives a cohort its own data for the graded labs; the trainer gives the code.
Without it the labs use the default data (variant A0), which the reference solutions describe.
The same code gives the same data on every computer.

## Graded labs, and what stops a copied solution

The five lab lines of the catalog entry are graded: 1.2, 2.1, 2.4, 3.3 and 3.4 (30% of the
course mark together). The other seven labs are additions, formative and not graded. The
reference solutions are public in `solutions/`, because later labs start from them and
participants learn from them after a lab. A graded lab's checker looks at the form of the
evidence only.

A variant code stops a reference that is copied unchanged, not one that is copied and run. The
reference files of every graded lab, copied into a lab started with another variant and run
with the lab's own commands, print that variant's counts, provider and change names, and the
checker accepts them. What changes, and what the reference still gives away, lab by lab:

| Lab | What the variant changes | What a copied reference gives on another variant |
|---|---|---|
| 1.2 Profile (AI-off) | nine of the twelve planted defects instead of twelve, at other providers, with other counts | A copied `proposals.md` alone names defects and counts the data does not hold. The reference `profile.sql`, run on the variant, prints its counts and shows a zero for each defect left out. Only the AI-off, in-room supervision protects this lab: no lab files open during it |
| 2.1 Gates | the hospital whose pricing breaks, and every count | The reference `rules.yml` runs on any variant (later labs start from it) and the run prints the variant's counts; the reasons in the reference `gate.md` fit any variant word for word |
| 2.4 Contract in CI | the new property's name, the promised latency, which amounts are retyped | The reference `compat_rules.yml` rejects the variant's breaking branch and accepts its bumped compatible one; the CI logs print the variant's names for `decision.md` |
| 3.3 Trace | the provider, and which consumers have read since the defective run | The consumer's message names the provider; the affected tables are the same for every variant; the event list shows which consumers read since the defective run |
| 3.4 Incident drill | the three hospitals and every amount | The roles, decisions and structure of the reference fit any variant; the timeline, the notice and the numbers come from the drill, which is timed in the room |

So the public references protect the marks only where the lab is done under supervision in the
room (1.2 and 3.4). Whether to keep the graded labs' references public is the Academy's
decision.

The capstone's generator is public too (`kit/core/gen.py`), so its planted defects can be read
in the source. The capstone is therefore marked mostly on what cannot be copied: the
participant's own repository history and runs, and a live review in which the assessor seeds an
incident that is not in this repository.

## What was run, and where

Every lab was run end to end from a fresh start with `uv run solutions/run.py` on Windows 11
(Python 3.12, through uv): 13 labs, 0 mismatches, in the course folder and in a fresh clone.
Labs 1.2, 2.1, 2.4, 3.3 and 3.4 were also started with a cohort variant code and run with the
reference files: the counts, providers and names changed as described above, and every checker
printed DONE. Not run yet: the labs on Linux and macOS, and
the capstone's workflow on GitHub Actions (the kit runs the same workflow file locally in lab
2.4; the hosted run happens in each participant's capstone repository).

## For trainers

Before you build, check or publish the course from a folder where labs were run, delete
`labs/work/` (or run the labs with `DAT204_WS` pointing elsewhere): the engine would otherwise
count the lab outputs as course files.

`solutions/answer_key.md` lists the planted defects and the reference values of every lab.
Marking notes for variants, the supervised check and the live-review incidents are in the
trainer pack, which is not part of this repository.
