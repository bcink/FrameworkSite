---
title: "A guard was red for 43 hours without anybody noticing"
shelf: "4 The incident log"
row: "A guard was red for 43 hours without anybody noticing"
source: "Week-four notes (for day 28), entry of day 28; Bearly Week-Four Review, days 22 to 28 (day 28), summary; Week-five notes (for day 35), carried open items"
source_set: "review session reports and notes"
method: "Written by hand from the sources. Every figure checked against them."
---

# A guard was red for 43 hours without anybody noticing

One of the project's guards compares the game's output against stored reference values and fails when they are different. From Day 26 to Day 28, for ~43 hours, it was failing. Nothing alerted to it because nothing was running it!

## The what

The guard is only guarding one area so only jobs in that area run it. In those 43 hours, no job of that "family" ran, so the guard was never leveraged.

This wasn't found until a job of that "family" finally ran (REPGOLD1, Day 28). The job rewrote 27 lines of reference values in two groups, 17 and 10 and set a fingerprint again.

## The cost

A guard showed green when in reality it was red for 43 hours.

The Review Session found two more things while going over the fix:

- One reference line was edited by hand earlier with nothing in the history to say so (whoopsies).
- The job that fixed it ran for 90 minutes against a budget of 45 where 40 of those minutes were a build made while the machine was busy.

The review agreed to the fix on reading it alone. It ran nothing and didn't verify the new values itself and said it made sure to say so.

## Why unseen?

This was a miss due to a lax trigger.

## Corrective action

The Review Session proposed two ways to close it and (per the rules) both need my confirmation.

1. Jobs that change the files the guard depends on run the guard no matter what family they belong to.
2. The morning report prints the state of each guard and fingerprint so a red one is seen within a day no matter who caused it.

The line "Any guard red unseen" is now part of the weekly review.

## Pending (which will have to be part of a subsequent weekly review)

On Day 29, the Lead still hadn't answered who runs this guard on the main tree. There is a known open item around guards that have only one type of thing that can trigger them.
