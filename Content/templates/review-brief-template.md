---
title: "Review brief template"
shelf: "Templates"
row: "Review brief template"
source: "Review brief"
source_set: "project framework brief templates"
method: "Scripted scrubbing pass. Wording otherwise taken directly from the project files."
---
# Review brief: attempt two on an item (Fable, read-only)

Template for the review job the attempt gate asks for (framework review day 0, items B6 and J31). Copy it to a per-item project file, fill the angle brackets, add it with `[job queue tool] add <REVCODE> [per-item project file] --item <slug> --review --model fable --budget 30`. The reviewer edits, builds and launches nothing (its one file, a per-item project file, excepted); it reads evidence and returns a verdict and at most one brief.

---

# <REVCODE>: review of <item slug> after <N> failed attempt(s)

Read-only review (planner): edit nothing, build nothing, launch nothing. Read the Agent Rules document "Your job". Budget 30 minutes. Lock name <REVCODE> (you will not take it).

**The operator's words:** "<his request, verbatim, with the date>"

**What was tried:** <CODE1> (<one line: technique, result>), <CODE2> (<one line>). Briefs: a per-item project file, a per-item project file. Hand-backs: a per-item project file, a per-item project file. Job records: a per-item project file, a per-item project file.

**Evidence to look at** (look at it, don't take the hand-backs' word): shots `<paths>`; the operator's picture a project folder; the reference `<path or description>`; logs `<paths>`; the code `<files and functions>`; Runbook section "<name>".

**Answer, in this order, under 400 words:**
1. **Technique verdict:** can the method the attempts used produce what the operator asked for? Name the dominant difference between the attempts' result and the reference in plain words (edge, softness, shape, scale, timing), and whether it is a tuning gap or a method gap.
2. **Root cause,** if the item is a bug: what the evidence shows, or that it was not reproduced and what exact scene and steps the operator should be asked for.
3. **Open questions for the operator,** at most three, that only he can answer (intent, taste, where he saw it).
4. **One follow-up brief or none:** if a third attempt is worth it, the complete brief for one builder (technique, files, budget, what proves it, the shot to send the operator). If not, say stop and why.

**Your file (week-four review item C, TOOLBATCH2):** write your answer to a per-item project file (the one file a reviewer writes) and commit it by pathspec with `BEARLY_AGENT=<REVCODE>`. Name that path in your hand-back (in `Commits:` or `Questions:`). `[handback check tool] --job` then records the evidence as `file`; a review with no committed file records `record`, which no job type accepts as clean, and the check prints a WARNING.

Report with the seven hand-back lines (the Agent Rules document "Hand-back"); Seen in game is "no: review" and Processes left is "none".
