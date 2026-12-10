---
title: "The budget clock and the attempt gate"
shelf: "5 Tools and guards"
row: "The budget clock and the attempt gate"
source: "AI OS Framework Report (full) day 23, sections 5.4, 6.2, 6.3 and 6.8; the guard counts of the rule situation review (day 28); Test waste review day 26"
source_set: "review session reports"
method: "Written by hand from the sources. Every figure checked against them. The tools' file names and source left out."
---

# The budget clock and the attempt gate

Two limits are applied to every job. Budget clocks enforce agent runtime limits while attempt gates enforce entire job attempt limits. Both are enforced by the queue tool and the lock and not by the subagent's own determination.

## The budget clock

Every job is queued with a budget in minutes. The budget clock begins when the job is dispatched.

| Point | What happens |
|---|---|
| 1.0 times the budget | The lock refuses further takes and runs with a message to commit and hand back. |
| 1.25 times | The health check raises an alarm. One message goes to the subagent to commit and hand back. |
| 1.5 times | The lock refuses with a message to hand back now and the health check prints STOP. The Lead stops the subagent and ends its processes. |

Committing is allowed. A subagent over its budget is allowed to save its work but it cannot use the machine past its allotted timeframe.

A budget can be extended but only with a written reason given to the Design Lead session and it requires its approval. The extension is recorded on the job.

From Day 21 to Day 28, the 1.5x refusal triggered 43 times. On Day 26 (the day covered in the test waste review), 26 of 57 jobs went over budget and 12 were extended. 11 of the 34 failed run requests were budget rejections.

## The attempt gate

Each job is queued against an item and the gate counts the attempts on that item.

- All first attempts clear.
- Retries are tightened down. A picture of the first result already sent to me or a review job on the item.
- **A third attempt** needs a finished review by the strongest model.
- If a bug still can't be reproduced or its cause isn't found after two tries, the third job goes to an investigator agent and not another builder agent.
- If I am the one that figures out the problem, my quote puts the item back to its first attempt.

The gate is enforced in 3 places - when a job is added to the queue, when it is started and in the actual hook that triggers when the Lead session spawns a subagent.

## Working around it

A job can be queued with no item if it provides a valid reason. This is also the way around the gate because a new name for the same work starts the count again. This, along with the reasons a job was added without an associated item is another important metric for the weekly review counts.

## Don't do what?

Neither one of these attempts to specify whether the budget was the right size or the item was well described. It really doesn't appropriate to try to limit those from this angle.
