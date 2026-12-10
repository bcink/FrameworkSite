---
title: "The second machine sat idle for a week"
shelf: "4 The incident log"
row: "The second machine sat idle for a week"
source: "Bearly Week-Four Review, days 22 to 28 (day 28), summary and finding A; Week-four notes (for day 28), entries of day 28"
source_set: "review session reports and notes"
method: "Written by hand from the sources. Every figure checked against them. Machine names and the flag's name left out."
---

# The second machine sat idle for a week

The project run the game on two machines - a desktop and a laptop. Runs are supposed to go to whichever one has less to do (with a balance of 2 on the desktop to one on the laptop). In week four, the laptop's share of game runs dropped from 36% to 12%. Every day of that week it sat idle for three to seven hours while the desktop had work queued.

## The what

Most game runs that week were sent with a flag that ties the run to the desktop. The flag exists for runs that actually need that machine, (rendering, etc) but it was being added to runs that didn't.

The tools weren't adding it, but rather the Lead's briefs. 147 subagent job briefs had the same copied sentence which was telling the baby agents to send its game runs with the flag. There was also an older sentence in the agent rulebook that was written for measured runs that said the same thing.

## The cost

Counted as "wall-clock minutes" in each 24 hours with a desktop request queued and no laptop run in progress, the seven days were 188, 260, 409, 375, 194, 262 and 310. That is 1998 minutes from Day 21 to Day 28.

The Review Session split those minutes by the reason the waiting work couldn't move.

| Reason the work stayed on the desktop | Idle minutes on the laptop |
|---|---:|
| The flag in the brief | 1,056 (53%) |
| Not tied at all | 425 |
| A naming rule for cinematic takes | 279 |
| A lock wait with no recorded reason | 69 |
| Packaging | 68 |
| An import | 46 |
| A test script | 30 |

In the same 7 days, 1,285 run requests had the flag. 753 were performance measuring, 52 were the frame bench, 7 were cinematic takes and 473 were other work.

## Why unseen?

A warning for exactly this existed and it triggered but there were three other things that botched it.

1. **There was no reason given with the warning.** It reported that work was "kept" on the desktop. This was a misinterpretation of the word "kept."
2. **The number it was showing was only half of the real one.** On the day it was checked, the warning showed 157 minutes where the full count was 318.
3. **The Review Session actually biffed this one at the start.** The weekly review blamed the naming rule for cinematic takes. When the minutes were split by reason, that rule accounted for 279 minutes and all of them were from one night. The review recorded its own finding as a mistake!

## Fix

- The warning now says why each piece of work was held (job LAPIDLE1, Day 28).
- A guard was not used. The Lead stops writing the flag into briefs without a reason and the rulebook sentence came to me for rewording.
- A later note proposes giving the laptop its own copy of the low-settings profile so performance and start-up runs aren't tied to the desktop by a path.

## Pending

The review watches the flag's idle minutes each day against about 150 a day in the week described above. It also watches the laptop's share of game runs each week.

## Learning?

Ignored warnings indicate a problem themselves. The number that mattered wasn't "how long was the laptop idle" but "how much of that work could have moved." This was super important to see because I don't care that a machine is idle necessarily - I care that it isn't doing work when it could be. The tools didn't record the reason at the moment the work was queued.
