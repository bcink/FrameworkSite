---
title: "17 machine hours of building for 72 game runs"
shelf: "4 The incident log"
row: "17 machine hours of building for 72 game runs"
source: "Test waste review day 26; Bearly Week-Four Review, days 22 to 28 (day 28), section 1"
source_set: "review session reports"
method: "Written by hand from the sources. Every figure checked against them."
---

# 17 machine hours of building for 72 game runs

On Day 26, the desktop spent 635 minutes holding the build lock for the runners and 371 minutes on baby agents' own compilings. That was 1006 minutes of building. The same day, it ran the game 72 times for 145 minutes in total. Four days earlier, we were at 340 game runs in a day.

That evening, I asked the Review Session where the day went (in much less nicer words).

## The what

57 jobs were started that day and 38 of them needed a game run to "prove" their work.

- 15 of those 38 ended with no game proof at all.
- 5 more jobs existed only to get proof that an earlier job missed. The thing wasn't working for 95 minutes.
- 26 of the 57 jobs went over budget and 12 were extended.
- Of 99 requests to the runners, 34 failed. 11 were refused for budget, 8 timed out behind a build, 5 were lost to another job's compile, 4 to a shader fault at start-up, 5 were ended by the idle watchdog or a script fault and 1 other.

## Why?

The Review Session found *four* issues:

1. **There were too many code jobs going at the same time for a single compile lock.** Four to five jobs that each needed a compile were started within minutes of each other. This happened twice in the day. They were all waiting on each other. The average runner build for game code grew from 1.5 minutes on Day 23 to 6.5 minutes.
2. **One change ended up getting built three separate times.** The subagent compiled it, then one runner slot built it and then the other slot built it again. A log line cost me 36 minutes of waste building games time for two runs.
3. **Commits that had no code in them were still waiting in the compile line.** A commit like that doesn't recompile, but 24 of them cost 66 minutes that day because the runner waited in line behind other compiles before finding out there was nothing to build.
4. **The incorrect type of test was used.** In three jobs, a fault in the simulation core that shows up about one run in four was chased through full game runs. Loops on the sim core only happen in seconds.

## Why unseen?

Literally everything worked as designed. There was nothing specifying how many jobs could be in the queue for compiling at any given time and I was stacking things up.

## The fix

Test tags and batching rules. [The test tags are on the framework section.](../framework/test-tags.md) A job now states what kind of test proves it so a fault in the simulation core isn't sent through a full game run.

## Subsequent measurements

Another example of the Review Session's value. Per item, Day 26 took 6.4 builds and 63.4 machine minutes. The day after took 4.9 and 36.6. [The per-day figures are on the numbers shelf.](../numbers/per-proven-item-by-day.md)

## Lesson

The guards themselves are only able to stop singular incorrect actions and my gap was at the oversight level. This is the exact reason an overarching review session is necessary.
