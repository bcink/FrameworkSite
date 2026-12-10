---
title: "The hand-back checker"
shelf: "5 Tools and guards"
row: "The hand-back checker"
source: "AI OS Framework Report (full) day 23, sections 5.6 and 6.5; Bearly Week-Four Review, days 22 to 28 (day 28), section 1"
source_set: "review session reports"
method: "Written by hand from the sources. Every figure checked against them. The tool's file name and source left out."
---

# The hand-back checker

When a subagent finishes, it doesn't try to tell the Lead what it did in some form of its own words. Instead, tt writes seven labeled lines and a tool checks those lines. The Lead cannot close a job whose report hasn't passed that specific check.

## The 7 lines

The report is kept under 200 words.

```
Result: done | partial | blocked | over budget: <done>; <not done>
Seen in game: yes <picture looked at> | no: <why>
Not checked: <what was not run or seen> | none
Commits: <which> | none
Budget: <used> of <allowed> min
Processes left: none | <what is running>
Questions: <for the lead> | none
```

A "no" on the second line has to give its reason. A headless test only, a build that failed or a look that needs my personal check.

## What a "no" looks like

- A report over the budget cap that doesn't say what is done and what isn't.
- "Processes left: none" while a registered process of that job is alive.
- A missing domain check line when the commits changed that domain's files. The overlap check for interface drawing is the example.
- A claim on shared files that is still held.
- A memory or performance number from a run that shared the machine or that started above 50 percent processor load or with compiler processes running. A frame-time number is accepted only from a measuring run or a laptop run.

When the report passes, the checker "stamps" the job's record. The queue won't close a job that doesn't have that stamp.

## The numbers

A hand-back is considered clean by the review if the evidence recorded for the job is the type of evidence that kind of job requires. That share was 71% of done jobs in week three and 60% in week four. The checker makes a report "well-formed." It doesn't just make the evidence look acceptable and the decreasing % is demonstration of the review's success.

## Can't do what?

This does another level of validation that the lines actually exist and match the logs - nothing hallucinated. The Lead can't just make some assessment on the subagent's word. This enforces evidence (screenshots or video) with any change for my own visual confirmation.
