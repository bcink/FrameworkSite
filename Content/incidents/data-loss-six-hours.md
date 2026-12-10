---
title: "A data loss that took six hours to tell me"
shelf: "4 The incident log"
row: "A data loss that took six hours to tell me"
source: "Week-four notes (for day 28), entries of day 26 and of day 28; Bearly Week-Four Review, days 22 to 28 (day 28), finding D"
source_set: "review session reports and notes"
method: "Written by hand from the sources. Every figure checked against them."
---

# A data loss that took six hours to tell me
On Day 26, a job's link deleted the terrain files in the project's main tree. Data loss? No - auto-restoration, but it wasn't flagged for 6 hours and I was not happy about it.

## What happened

Subagents do their work inside their own copies of the project (not the main tree). One job (REDSUITE1) made a link from its own folder into the main tree. If the source of the link were to be deleted instead of the link, well, yeah. Through that link the main tree's terrain files were erased.

The files were restored in full from the repo, and the main tree was clean afterwards.

## The cost

Nothing tangible but it was time. For six hours, the main tree was damaged and repaired without me knowing either... If the restore had been incomplete for any reason, this would have turned into a less than welcomed investigation and restoration instead.

## Why unseen?

There was a check for links into the main tree, but it only ran when a job handed its work back. Too late though because it was gone.

The delay in reporting was from a different reason. The files were back and nothing in the rulebooks said that a loss in the main tree gets reported right away even when it has been restored. The Review Session was reading the night's tool changes and asked two questions - "What prevents this now" and "was the operator told?" The Design Lead Session told me only at that time.

## The fix

The same night (job LINKGUARD1, Day 26):

- A line in the agent rules that says no link from a working copy or a scratch folder into the main tree.
- The lock tool refuses to take the lock, build or run when a link like that exists. Rejections happen prior to the hand-back.
- The health check prints a problem line for it.
- A test that proves with a real child process that the write guard fires.

Two days later (Day 28), the Design Lead's rulebook got the reporting rule the review asked for. A loss or a restore in the main tree is reported to me in the same turn.

## Learned

The thing's ability to delete was a gap with the tool coupled with the gap in the reporting delay. This required a rule and review.
