---
title: "A single start flag caused 982 empty windows"
shelf: "4 The incident log"
row: "A single start flag caused 982 empty windows"
source: "Week-five notes (for day 35), entries of day 29"
source_set: "review session notes"
method: "Written by hand from the source. Every figure checked against it."
---

# A single start flag caused 982 empty windows

On the morning of Day 29, I found *982* empty terminal windows open on the desktop.

## The what

The game lock tool starts two helper processes - one watches a hold and the other is a watchdog that ends a game whose run has stopped. Both were started with a flag that detaches the process from its parent's console. A detached process has no console of its own, so every time one of them ran a small console command the system gave that command a new window to call its own O_o

This is the cause as the Lead Design Session reported it.

## The cost

The sources showed no lost work and no failed runs from it. They simple showed 982 windows for me to find.

## Why unseen?

The review saw these two start sites the day before and decided to leave them alone. Its own note on the incident counts this as a miss on its side (do we give props for hindsight?). The two start sites were on an allow list in the test that guards against detached starts.

Literal 982 window spam on the desktop. I am the only one who looks at that screen.

## The fix

- Both helpers now start with no window in their own process group (job WINLEAK2, Day 29). The review agreed and checked that no detached start is left in the tools outside the tests.
- The allow-list entries that let the two start sites through were removed and a test was added that fails if the detaching flag appears at any start site (job WDPROOF1).
- The job provides the evidence. A stand-in process is handed to the real watchdog with a near deadline, the process that started it is ended from outside and the watchdog then has to end the whole process tree and release the lock.

The watchdog fix is important. At the highest level, as long as the computer is running, the watchdog must also be running. Changing its start without a live "proof" would have just made the underlying problem invisible so-to-speak. The review asked for that "proof" before the next overnight run.

## Pending

Why the windows started on Day 28 and not earlier isn't known and has been recorded as such. The terminal process that held them started that day, one minute before a restart of the serve loops. That time is the Lead's figure and wasn't checked by the review or myself in any subsequent deep-dive.

## Learn

Allow lists contain unapplied rules from lessons learned and they are associated with an explicit reason. This is also important for incident management.
