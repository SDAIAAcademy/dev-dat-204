---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "2.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D2_4_contract_ci.html"
---

# Lab 2.4 · Version a contract and reject a breaking change

Make the contract workflow reject the producer's breaking change and accept the compatible one once its version is bumped (graded)

Day 2 · Session 4: Versions in CI

### Goal

Make the contract workflow reject the producer's breaking change and accept the compatible one once its version is bumped, with the runs to show it.

## What you need

- The course kit and the cohort's variant code in place of K7Q2. The lab makes a git repository with the contract at version 1.1.0 on `main`, a workflow, and two branches from the claims intake team: `change-a` and `change-b`
- The workflow file is GitHub Actions syntax; the kit runs it locally the way a pull request is checked, so no account is needed
- AI policy: **tutor**. Ask about semantic versions or a git command; paste no files from the lab into an assistant
- Graded lab (one of five). Marked on your variant: the CI logs, `compat_rules.yml` and `decision.md`

### Start the lab and read the history 4 min

```bash
# file: terminal
uv run kit/lab.py start 2.4 --variant K7Q2
git -C work/2.4 log --oneline --all
git -C work/2.4 diff main change-b
```

If git has no name for you on this computer, give it one for this repository only:

```bash
# file: terminal
git -C work/2.4 config user.name "Participant A"
git -C work/2.4 config user.email participant-a@example.invalid
```

### Run the workflow on both branches 5 min

```bash
# file: terminal
uv run kit/dq.py ci 2.4 --ref change-a
uv run kit/dq.py ci 2.4 --ref change-b
```

Read each log in `work/2.4/ci-logs/`. One branch fails for the wrong reason and the other passes when it should not.

### Decide what breaks a consumer 8 min

Edit `contracts/compat_rules.yml` on `main`: list as breaking every kind of change that makes a consumer's query, load or plan fail without the consumer changing anything. The kinds are listed in `ci/contract_check.py`. Commit on `main`:

```bash
# file: terminal
git -C work/2.4 commit -am "Treat changes that break consumers as breaking"
```

### Bump the compatible change 6 min

On `change-a`, move the version by the step its changes need, commit, return to `main` and run the workflow on `change-a` again.

```bash
# file: terminal
git -C work/2.4 switch change-a
```

Edit the version in `claims_feed.odcs.yaml`, in `work/2.4/contracts/`, then:

```bash
# file: terminal
git -C work/2.4 commit -am "Bump the claims feed contract for two compatible changes"
git -C work/2.4 switch main
uv run kit/dq.py ci 2.4 --ref change-a
```

### Reject the breaking change 4 min

```bash
# file: terminal
uv run kit/dq.py ci 2.4 --ref change-b
```

The run now names each breaking change. A new version number does not make it acceptable.

### Write the decisions 6 min

Fill `work/2.4/decision.md`: each change on each branch with its kind and class, what you changed, which consumer `change-b` would break, and how the producer can make the same change without breaking anyone. Commit it on `main` with `git -C work/2.4 commit -am "Record the decisions"`.

### Check the form 2 min

```bash
# file: terminal
uv run kit/lab.py check 2.4
```

### ✱ Stretch

Write the first step of the producer's safe version of `change-b` on a new branch, and show that the workflow accepts it.

## Check yourself

1. Why did `change-b` pass with the starting rules, although it would break the actuarial pack?
2. Which version step did `change-a` need, and why not a patch?
3. Who owns `compat_rules.yml`, and why not the producer?
