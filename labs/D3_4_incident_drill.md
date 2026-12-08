---
course: "Data Quality, Contracts and Observability"
code: "DEV-DAT-204"
version: "2027.1.0"
lab: "3.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/dev-dat-204/labs/D3_4_incident_drill.html"
---

# Lab 3.4 · Timed incident drill with consumer notice

Lead a timed incident from the first alert to a written decision, a consumer notice and a blameless review (graded)

Day 3 · Session 4: The incident

### Goal

Lead a timed data incident from the first alert to a written decision, a consumer notice that exposes no record, and a blameless review with owned actions.

## What you need

- The course kit and the cohort's variant code in place of K7Q2. Today's run has finished with warnings; the payment run is due. Messages arrive as minutes pass
- AI policy: **tutor**, including during the drill: an assistant may help you structure a notice or a review from your own words; paste no rows, codes, amounts or events into it
- Graded lab (one of five). Marked on your variant: `drill/timeline.md`, `drill/notice.md` and `drill/review.md`

### Start the lab and the drill 2 min

```bash
# file: terminal
uv run kit/lab.py start 3.4 --variant K7Q2
uv run kit/dq.py drill 3.4 start
```

The clock starts now. Keep `work/3.4/drill/timeline.md` open and write each action with its T+ minute as you go.

### Run the incident 22 min

```bash
# file: terminal
uv run kit/dq.py drill 3.4 next
uv run kit/dq.py results 3.4
uv run kit/dq.py lineage 3.4 --downstream stg.claim_lines
```

Run `drill 3.4 next` whenever the last message says a new one is due. Answer each team in the timeline, find the cause with queries and events, give the payments team a recommendation in writing, and send `drill/notice.md` to the consumers before the drill ends. Decide only what is yours to decide.

### Write the review 9 min

Fill `drill/review.md`: summary, impact, timeline, root cause, what went well, what you will change, and at least three actions, each owned by a role with a due duration. Blame the system, not a person.

### Check the form 2 min

```bash
# file: terminal
uv run kit/lab.py check 3.4
```

### ✱ Stretch

Write the correction you would run after the producer resends the file, and how you would show the consumers that the corrected tables are right.

## Check yourself

1. Which decision did you recommend to the payments team, and who made it?
2. What did you tell the data protection officer, and on what evidence?
3. Which sentence of your notice would let a reader find a member or a claim, if any?
