---
title: "A tool that passed 27 tests but was right for only 2 of 21 real lines"
shelf: "4 The incident log"
row: "A tool that passed 27 tests but was right for only 2 of 21 real lines"
source: "Week-four notes (for day 28), entry of day 27; Bearly Week-Four Review, days 22 to 28 (day 28), finding I; Rule situation review (day 28), finding 4"
source_set: "review session reports and notes"
method: "Written by hand from the sources. Every figure checked against them. My quoted words left out."
---

# A tool that passed 27 tests but was right for only 2 of 21 real lines
On Day 27, a change to the job queue came in for review (job TODOMOVE1). When a job closed, it was supposed to move the matching line of the to-do list to the done section. 27 test cases passed according to the suite but that was incorrect, save for 2.

## The what

The tool found a job's to-do line by matching it against my "go" recorded on the job. But a "go" is often a short yes and not the words of the to-do line (I tend to talk human to the robot at times). Those two words rarely have anything in common...

The Review Session didn't stop at the suite and it took a copy of the real list from before a commit that removed 21 lines and ran the tool's matcher against that one instead!

| Of 21 real lines | Count |
|---|---:|
| Found and right | 2 |
| Found and wrong | 2 |
| Missed | 17 |

One of the two wrong matches was a note line that just so happened to have the words of a go-ahead in it.

## Potential cost

The tool was written to refuse a job whose line it couldn't find. Of 725 jobs closed since Day 20, 330 had a go-ahead and 317 of those would have been refused and needed an override. That is about 45 a day.

That was all rejected by the Review Session.

## Tests didn't hold

The test cases came from the original designing plan, not the list. The tool worked as designed (which was just poorly). Yes, we can call this operator error if we must!

The rule review of the same week found three other suites that only searched the source text for a phrase and one that passed only because its "stand-in" was different from the live.

## The fix

- The review objected with one objection on the match key.
- It sent a different design. When a job gets queued, it gets linked to its to-do line using its own field. Only a job that has the field but no matching line gets refused. The line gets moved once the last job linked to it closes. A follow-up job (TODOMOVE2) used that design the same day.
- The review proposed a standing practice. Any tool that calls a file must have a test case that includes the file in question.

## Learned practice in action

The tool worked by design. This would have been missed entirely without a review process in-place.
