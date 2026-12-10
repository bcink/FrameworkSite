---
title: "The morning report and the health check"
shelf: "5 Tools and guards"
row: "The morning report and the health check"
source: "AI OS Framework Report (full) day 23, sections 5.7 and 6.8; Lead Operations, the morning report section; Bearly Week-Four Review, days 22 to 28 (day 28), finding B"
source_set: "review session reports; project framework documents"
method: "Written by hand from the sources. Every figure checked against them. The tools' file names and source left out."
---

# The morning report and the health check

Both of these tools check the entire system on a schedule and report anything that is wrong. The health check runs every 15 minutes while the environment is operational and the morning report runs... every morning.

## The health check

The Lead runs it at the start of every recurring check. It heartbeats every 15 minutes while subagents are running and hourly when the queue is empty.

The below gets reported:

- The state of each lock and any hold past its limit.
- Each runner's status.
- Whether each registered process is alive and any leftovers.
- Every job's position against its budget.
- Stale claims on shared files.
- My "state" flag.

**Key actions.** Any alarm at 1.25x a job's budget gets one message to the subagent to commit its work and do a hand back. A STOP at 1.5x causes the Design Lead to stop the subagent and kill its running processes.

Two changes made this work -

- **A problem is reported once.** A problem that hasn't changed since the last check is summarized in one line. Problem lines dropped from 639 to 167 in a week.
- **The check and the heartbeat happen in the same call.** The health check ends by writing the Lead's heartbeat. It is either "working," "with the codes of the running and queued jobs," or "idle." Before that, the Lead session made about 500 health calls and 980 heartbeat calls a week and each one was a result in its own context window (not good).

## A heartbeat and a watchdog sitting in a tree...

The scheduled heartbeat would catch a stuck Lead session. A scheduled task outside the session runs every 15 minutes and when the app starts. If the Lead said "working" and its last beat is older than 35 minutes, or the machine restarted after the last beat, the task wakes the Lead session by message or checks in read-only itself and it tells me directly.

The Lead turns the watchdog on when it's working and turns it back off when it's idle.

## All potential working queues get filled with queued actions

On Day 23, after the queue sat empty for about two and a half hours overnight, this rule changed - when the last subagent finishes, the Lead queues and starts the next independent open item before its turn ends. Then, the health check drops to hourly instead of being canceled. An item that needs my own input isn't considered an independent open item.

*Note this is an advisory rule with a warning.* That is more than 90 minutes between the last job's finish and the next job being queued while independent work was listed.

## The morning report

Once a day, the tool runs the daily jobs and prints each of the below results:

- The per-day table of builds and machine time from the job records.
- The nightly regression, which runs the headless flight cases and compares them with the last run.
- The framework self-test.
- A quick pass of the weekly rule review.
- A dry run of the scratch sweep and a scan for stray files.
- The table of subagent token cost.

The report outputs a list for the Lead Session that includes orphaned and stray items, jobs whose evidence has stayed at "record only" for over 24 hours and the times a budget cap was lifted.

What the Lead does with each line is fixed in scope. A changed line in the nightly regression comes to me with a job rand between the two runs. A failed self-test is fixed before the day's "dispatches." The report also prints builds per proven item and machine minutes per proven item next to last week's. The Review Session flags anything that got worse the same day as part of its job.

Bookkeeping commits only happen in the morning report. If it hasn't run for 26 hours, the health check reports a problem.

## Potential gaps for subsequent week's VRs -

- **A session stuck on a permission prompt.** It's at a higher level due to no other checks for it. One session's test waited about six hours on one.
- **Guards that only get run by one kind of job.** [One was red for 43 hours.](../incidents/guard-red-43-hours.md) The review recommends that the morning report print the state of every guard with a single caller.
- **Warnings that just get accepted.** This is strictly a reporting mechanism and nothing changes automatically from this report. [That is how the second machine sat idle for a week.](../incidents/second-machine-idle.md)
