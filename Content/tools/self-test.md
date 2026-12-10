---
title: "The self-test: 125 suites and costs"
shelf: "5 Tools and guards"
row: "The self-test: 125 suites and costs"
source: "AI OS Framework Report (full) day 23, section 6.11; Bearly Week-Four Review, days 22 to 28 (day 28), summary, section 1 and findings B and I; Week-four notes and Week-five notes, self-test entries; the guard counts of the rule situation review (day 28)"
source_set: "review session reports and notes"
method: "Written by hand from the sources. Every figure checked against them. The tool's file name and source left out."
---

# The self-test: 125 suites and costs
The framework's tools have their own tests and one command executes them. They end with a single line that says how many suites and cases passed. Any tool or rulebook change must have it to commit.

## Growth

| Date | Suites | Cases |
|---|---:|---:|
| Day 7 | | 75 |
| Day 14 | | 879 |
| Day 21 | | 1,450 |
| Day 23 | 59 | 2,109 |
| Day 28, morning | 122 | 4,416 |
| Day 28, afternoon | 125 | 4,595 |

## Test rules

- **Every test gets a temporary folder.** The tools read their paths from the environment so a test points them at "scratch" and never at the live queue, records or locks.
- If a test touches the real run folder or the real marker folder, a guard fails the run. Touching includes opening, listing, creating, removing or renaming anything in there.
- **A guard fails the run if a test file isn't on the suite list or if a case sits after the exit.** In week three, one of the problems was test cases that were never actually running.

## Gates what?

The self-test is, in and of itself, the gate for rulebook commits and for tool commits. It runs every morning as part of the morning report. From Day 21 to Day 28, a commit was stopped 24 times because the self-test was stale or had failed.

## Cost?

The self-test itself became the largest cost.

- A run took 13 minutes on a busy machine at 4,416 cases and 16 minutes 45 seconds at 4,573 cases later the same day.
- The Lead alone ran it 124 times in the week.
- Any tool job costs a full run (two sometimes), a review and a lot of the time the serve loops have to be restarted too. There were 150 of those commits in the week and 42 on one day.

When I asked the Vault Review session, it suggested "sharing that cost." A day's worth of tool changes get batched into a single run and not per every single commit. Since my addition of the rule of one tool lane, the daily count was 11, 11, 9 and 2.

The self-test does not record the timings of its own work. The times above were taken from the Review Session.

## Can't catch what?

Strictly a tooling self-pass that it does what it is designed to - susceptible to human error and should always have review oversight. The Review Session's list of what got through is probably the best part of this page:

- **Its own guard has a blind spot that I know about.** The guard that keeps tests out of the real folders sees calls made in the test's own language and not child processes. A child process that wrote to the real temporary folder passed it. This was found by counting folders before and after a run.
- **It can pass even when a suite is failing.** On Day 25, the self-test reported PASS over a suite that failed when run by hand.
- **There are suites that it can't prove.** Thirteen suites can't be proven by the self-test's temporary copy.
- **Tests that were written based on the design.** [A suite of 27 cases passed on a tool that was right for 2 of 21 real lines.](../incidents/tests-passed-tool-wrong.md)
- **Tests that used a made-up record.** [A fix passed its tests but never fired](../../incident.html) because the test's record didn't look like the real one.
