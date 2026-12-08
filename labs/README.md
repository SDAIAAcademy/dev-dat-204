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
The same code gives the same data on every computer. The capstone has no variant code: see below.

## Graded labs, and what stops a copied solution

The five lab lines of the catalog entry are graded: 1.2, 2.1, 2.4, 3.3 and 3.4 (30% of the
course mark together). The other seven labs are additions, formative and not graded. The
reference solutions are public in `solutions/`, because later labs start from them and
participants learn from them after a lab. A graded lab's checker looks at the form of the
evidence only.

A variant code makes a reference copied unchanged wrong for the cohort's data, but it does not
stop a participant from using the reference as a model: the rules, reasons and decisions of the
references fit any variant. Lab by lab:

| Lab | What the variant changes | What the reference still gives on another variant |
|---|---|---|
| 1.2 Profile (AI-off) | nine of the twelve planted defects instead of twelve, at other providers, with other counts | A copied `proposals.md` names defects and counts the cohort's data does not hold, but the reference queries fit any variant. Only the AI-off, in-room supervision protects this lab: `solutions/` stays closed during it |
| 2.1 Gates | the hospital whose pricing breaks, and every count | The reference `rules.yml` runs on any variant, because later labs start from it, and the reasons in the reference `gate.md` fit any variant word for word |
| 2.4 Contract in CI | the new property's name, the promised latency, which amounts are retyped | The reference `compat_rules.yml` fits any variant; only the names in `decision.md` differ |
| 3.3 Trace | the provider, and which consumers have read since the defective run | The set of affected tables is the same for every variant |
| 3.4 Incident drill | the three hospitals and every amount | The roles, decisions and structure of the reference fit any variant; the timeline, the notice and the numbers come from the drill, which is timed in the room |

So the public references protect the marks only where the lab is done under supervision in the
room (1.2 and 3.4). Whether to keep the graded labs' references public is the Academy's
decision.

## The capstone's data

The capstone pipeline's four feeds are provided as data files in `kit/start/capstone/data/raw`,
and `uv run kit/lab.py start capstone` copies them into the capstone repository. The kit's
generator does not make them, and nothing in this repository describes what they hold: profiling
them is part of the capstone. A trainer may give a cohort its own files instead; the cohort then
starts with `uv run kit/lab.py start capstone --data <folder of the four files>`. Without them the
provided files are used, so the capstone runs from this repository alone.

The capstone is marked mostly on what cannot be copied: the participant's own repository
history and runs, and a live review in which the assessor seeds an incident that is not in this
repository.

## What was run, and where

Every lab was run end to end from a fresh start with `uv run solutions/run.py` on Windows 11
(Python 3.12, through uv): 13 labs, 0 mismatches. Labs 1.2 and 2.1 were also started with a
cohort variant code and run with the reference files: the counts and the provider changed as
described above. Not run yet: the labs on Linux and macOS, and
the capstone's workflow on GitHub Actions (the kit runs the same workflow file locally in lab
2.4; the hosted run happens in each participant's capstone repository).

## For trainers

Before you build, check or publish the course from a folder where labs were run, delete
`labs/work/` (or run the labs with `DAT204_WS` pointing elsewhere): the engine would otherwise
count the lab outputs as course files.

`solutions/answer_key.md` lists the planted defects and the reference values of every lab.
Marking notes for variants, the supervised check, the capstone's data and the live-review
incidents are in the trainer pack, which is not part of this repository.
