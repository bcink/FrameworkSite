---
title: "Lead operations: the step by step"
shelf: "2 The project framework"
row: "Lead operations: the step by step"
source: "Lead Operations"
source_set: "project framework documents"
method: "Condensed by hand but directly from the Lead's operations document. Every step is kept. Tool commands, job codes and file names left out."
---
# Lead operations: the step by step

The Lead's Rulebook and how it works. It covers restarting a Lead session, the runners, performance runs, health checks, the heartbeat, attempts, the morning report and batching. The day in brackets directs to the ruling behind it.

## Restart

A new Lead session does these in order after a bad compaction or an app restart. (Day 13)

1. **Read** the rulebook, then the state document and then the last screen of the decisions record.
2. **Register itself.** The new session records its own id with the heartbeat tool so the watchdog knows to wake this session (the old one is gone). Very critically, all architecture boundaries are defined within the tools, never within a model's context window. (Day 14)
3. **Any change to this method should keep in mind closely that results from any subagent of an old session are gone.** For each job the queue shows as running:
   - Read its record, its hand-back and its commits.
   - If it handed back, close it. Closing also moves the job's to-do lines to "waiting on the operator." (Day 27)
   - If it didn't, end its leftover processes, release its claim on shared files and dispatch it again from its brief with a note of what already landed.
4. If a job is holding a lock but has no live process anymore, the hold is considered stale. It will release by itself after 20 minutes or the Lead can clear it.
5. **Runners.** Sometimes old serve loops are still running after their session is gone. Check for them first, stop them by stop file and wait for them to exit. Only then start this session's loops under the Lead's own lock hold. A second loop cannot start in parallel to an existing one. That served requests twice on Day 14.
6. **Health check and watchdog.** Start the recurring health check and switch the watchdog on.
7. **Spread the runs.** When requests are waiting on the desktop and the laptop is idle, the rebalancer moves them.
8. **Morning report** once a day.
9. **My state** is set only on my words.

The first time a restart actually happens, it gets timed. How long it took and whatever this page missed get written down so the page can be fixed. (Day 13)

## (Marathon) Runners!

**The build runner** (Day 0)
- The runner has its own build tree at the head of the main line. A request only builds the head and the tree isn't touched.
- Builders ask for runs through the request tool. The Lead checks the loop at every health check and restarts it if it died.
- **Red head.** When the head fails to build, the runner serves requests on the newest commit that did build and marks the head red. The Lead fixes or reverts it before any other dispatch and sends one message to the subagent whose commit broke it. The subagent's budget keeps ticking. (Day 3)
- **Before a revert,** check the lock log for that build's take and release lines. Nothing is allowed to randomly start building or reverting without an active task. This came after a wrong revert. (Day 3)

**The second desktop slot** (Day 21)
- A second serve loop serves the same queue from its own build tree. Its first full build takes 20 to 40 minutes so it runs when the queue is quiet.
- A loop claims a request by renaming it. Precedence restricts duplicate loops.
- Slot 2 only takes game runs that produce shots. Measuring runs, packages, imports, test scripts and cinematic captures stay on slot 1.
- The Lead starts the loops from its own shell. They are not allowed to run as hidden tasks. (Day 23)
- To restart both, stop them by stop file, wait until no loop is left and then start slot 1 followed by slot 2. Slot 2 refuses to start unless slot 1 is alive on runner code at least as new as its own.

**The laptop loop** (Day 8, Day 20)
- The Lead also runs a serve loop on the laptop and restarts both machines' loops after a runner tool change.
- The rebalancer works both ways. A waiting request moves from the machine with more to the one with less while the gap is 2 or more.
- Some requests stay where they are. A measurement pair that has started, a request tied to one machine, look jobs and interface checks.
- Wait until the laptop is idle and its lock is free before restarting its loop. Stopping it mid-request leaves the laptop lock held. (Day 13)
- A laptop run over 1920 by 1080 is cut to 1600 by 900 in a window and the record says so. Laptop timings are only compared with laptop timings. (Day 20)

**Limits and times** (Day 23)
- A run's time limit grows with the compiles running at launch. 300 seconds with three compiles running becomes 750 and the cap is set at 1200.
- A run's record splits the game's own run time from its wait time.
- The desktop runner skips one start-up check that a player's launch still makes. If a start-up time is being reported as what a player would see, the report has to explicitly say that.
- A material import opens a visible editor window on the desktop for about 20 seconds. Never schedule one while I am looking at the screen without saying so. (Day 24)

## Ensuring performance testing happens *by itself*

This enforces clean performance baseline metrics by ensuring that nothing else is actively using the computer (such as me testing the game myself, or doing something on the side, or something else is using the game or rendering or whatever it is). (Day 21)

- A measuring request writes a performance hold as soon as it starts to wait.
- The serve loops don't pick up any new requests for as long as the hold is active. A new game in either slot waits up to 15 minutes. After that a runner request goes back to the front of the queue and fails only after 6 requeues.
- Compiles and the project's heavy tools wait too. A held compile goes ahead after 45 minutes and says so in the log.
- The measuring run starts once no game is running in the other slot and no engine compile is running. It records the processor load and the compiler processes at its start. It waits at most 45 minutes.
- Holds are always lifted at the end of a run, regardless of how it ended.
- A hold has a maximum age. Waiting is 75 minutes and running is the run's own limit plus 5. Past that it is ignored and logged once. The health check prints a problem for a hold older than 30 minutes.
- If a hold gets stuck, the Lead clears it with a logged command. Nobody is allowed to just delete the file.
- Every run's result says whether the other slot had a request in progress at any point, split into a game and a build.
- The laptop runs don't get held back.

The hand-back checker refuses the below scenarios:

- A memory or performance number from a run that shared the machine.
- A number from a run that started above 50 percent processor load or with compiler processes running.
- A frame-time number from anything but a measuring run or a laptop run.

There is one known gap - a raw command typed without the wait isn't stopped by any project tool.

## Health checks!

- **Every 15 minutes while subagents run and hourly when idle.** Hourly checks cannot be canceled for any reason (idle queue prevention). (Day 0, Day 23)
- **Each check starts with the health tool** and acts on every problem line. Ensure the health check is functioning or the report must indicate an unhealthy status. (Day 0)
- **Key actions.** At 1.25 times the budget, the subagent gets one message telling it to commit whatever works and hand back. At 1.5 times, the Lead stops the subagent and kills its processes. (Day 0)
- **Holds.** A stale hold releases itself after 20 minutes. If a hold is older than 30 minutes and its owner is still alive, the Lead has to go look at it.
- Both the health check and the heartbeat check take place by a single call. Switching the watchdog on and off stays with the Lead. (Day 21)
- **Hand-back digest.** The checker ends with a one-line digest. The Lead reads the full report only when it is partial, blocked, over budget, has a question or has no evidence. (Day 21)

**Waiting and silence** (Day 23)
- When the Lead hands work to another session, machine or person, it opens a waiting record with an expected time and closes it on the answer.
- The health check prints a problem for a record past due, for a transcript that ends on a tool call with no result for over 12 minutes and for a job silent over 20 minutes.
- For either of these, the Lead tells me one time and then leaves it alone. It never answers a prompt, asks another session to run the refused thing or changes a permission setting.
- Oversight is necessary in the event the design lead gets stuck on a prompt.
- Every alarm is logged and marked real or false so the 20 minute limit can be judged later.

## Heartbeat and watchdog

- Every health check ends with a heartbeat. It is "working" with the job codes or "idle" when nothing independent is left to start. (Day 7)
- A scheduled task outside the session checks the heartbeat every 15 minutes and when the app starts. If the Lead said "working" and its last beat is older than 35 minutes, the task messages the Lead session to check in or does a read-only check-in itself. It also notifies me.
- The Lead switches the watchdog on when it beats working and off when it beats idle. It archives finished watchdog sessions at each check so they don't pile up. (Day 8)
- A health check is limited to its active host session or app so the watchdog operates above that level.

## Notes, motion and what is pending

(Day 21)

- A fix brief has every note of mine on the item as a numbered line.
- The hand-back checker refuses a hand-back that answers fewer notes than the brief has.
- A "done" on a note about motion needs an every-frame strip that exists. Before it sends me a motion take, the Lead has to look at the strip itself (the sheet doesn't count).
- At every "anything pending?" comment and at each batch close, the Lead regenerates the waiting list and reads me its first line.
- The weekly rule review counts how often a partial take was named to me without saying it wasn't for a verdict.

## The "needs" gate

- The queue refuses a job whose plan has an unanswered "needs" line naming it. The line is marked answered with my words. (Day 21)
- Adding a sentence that says the job can start without the answer does not get it through the gate.
- The three-question rule stays advisory.

## Who runs, attempts and check sheets

- **Two simulation core subagents at once.** Each brief names the other's claimed files. The later one to land re-pins its fingerprint last and merges any shared file. (Day 12)
- **Attempts get counted for each item and for each step.** Restrictions are put in-place here to prevent runaway loops. If a step isn't named in the plan, it gets counted as the next attempt. The review a third attempt waits for is a Fable job. (Day 0)
- **A check sheet has** which build, what to open, the keys, the slider names with their defaults, the settings, the log line to read and what wasn't checked.
- **Where runs go.** A job's runs go to the desktop by default.

## Morning reports (because it usually runs all night and this is a great time to have coffee and review statuses)

(Day 13)

- One tool runs the compute table, the nightly regression, the framework self-test, a quick rule review, a dry run of the scratch sweep and a stray scan. It adds the token-cost table.
- It prints a list for the Lead with orphans, strays, jobs left at "record only" evidence for over 24 hours and the times a cap was lifted.
- A changed nightly line comes to me with the job that landed between the runs.
- A failed self-test is fixed before the day's dispatches.
- Every stray and orphan is attributed or I am asked about it directly.
- The health check reports "a problem" when the report is over 26 hours old.

## Batching

(Day 26)

- Two or more items from me are grouped by what shares a build and a test tag. Every group becomes a single job that has all of the changes in it. There is a single compile, a single run that covers everything in the group and a single retest. Each item keeps its own brief as its spec.
- Some things don't get grouped. Bugs where the cause isn't known, faults that only happen sometimes, sim core changes that re-pin on their own and any look that I want to dial in myself.
- **Limits.** Four items and 90 minutes per batch at most. Simulation core items batch separately from game code. Each item gets its own commit. An item still breaking the build after one fix round is taken out and reported and the rest continue.
- The attempt gate still applies to each item individually. So do my look approvals, which have to happen before anything gets packaged.
- **Plan check.** For three or more items, the Lead sends the Review Session the grouping and the expected build count before queuing. If there is a cheaper way to do it, the Review Session usually comes back with that plan within a few minutes.
- **A metric that always gets printed.** The morning report prints builds per proven item and machine minutes per proven item next to last week's. On Day 26 that was about 64 builds for about 25 proven items.
- A specific question associated with the weekly review is: What is the unit of work and what does each unit pay that could be shared?
- **To-do lines.** A job that comes from a to-do line is linked to it when queued. When the job gets closed, only those lines get moved. A line shared by several jobs moves when the last one closes. Links are not interpreted as an approval. (Day 27)
