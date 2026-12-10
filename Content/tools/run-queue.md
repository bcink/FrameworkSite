---
title: "The run queue and the serve loops"
shelf: "5 Tools and guards"
row: "The run queue and the serve loops"
source: "AI OS Framework Report (full) day 23, sections 5.5, 5.6, 5.7 and 6.4"
source_set: "review session reports"
method: "Written by hand from the source. Every figure checked against it. The tools' file names and source left out."
---

# The run queue and the serve loops

Builders send their requests to the runners, which handle launching the game on their behalf on a build that was created by that runner.

## The request

A subagent files a request with its job code, a time limit and the arguments for the game. It can ask to wait for the result. Requests are files named by the second and a sequence number plus the job code.

The request tool refuses a timed script with a real-time gap over a limit and a long script that never speeds time up unless a reason is given. The reasons get counted every week.

## The "serve" loop

Serve loops are processes that the Lead starts and they stay running. Every game slot gets one, so there are two on the desktop and one on the laptop. Every one gets its own build tree, lock and window.

For every request, a loop does the below, in order:

1. Writes a heartbeat.
2. Restores the engine's rewritten settings files in its tree.
3. Builds whatever the head of the main line is.
4. Runs the game under the lock in the job's name.
5. Writes the result into the job's record with the commit that ran and a note when the subagent's own commit isn't in it.

The Lead checks each loop at every health check (heartbeat) and restarts one that has died. A loop can be stopped cleanly with a stop file.

## Red and green

The loop builds the head and if there is a build problem, loop health goes red.

- **Red** means the head fails to build. After that, the loop serves requests using the most recent commit that built successfully. That commit gets checked out and built in full so that the game matches its libraries. The job's record says which commit it ran on and since when the head has been red.
- **Green.** Loop health goes green when a head builds successfully.
- **Refused.** Runs allowed to be rejected without triggering any alerts or anything else. These always defer back to the Lead Design Session. What this looks like in practice is the Design Session often extending the budgets of baby agents due to a backlog in the queue. The lock refused the build for budget or for a name.

The Lead's rule for red is "immediate." It must fix or revert a red head before any other dispatch, with one message to the subagent whose commit broke it. Before a revert, the lock's log has to show that build's take and release lines. If something cannot be taken, it is not allowed to build something and if it can't build something it can't revert something.

A failed build keeps every compiler and linker error line and the path of the full log. A red note with only the tail of a log would be pretty useless otherwise.

## Two machines

The desktop takes the first 2 active working jobs and anything tertiary goes to the laptop. By default a job's runs go to the desktop. Anything that would have had to wait goes to the laptop.

A "rebalancer" moves a waiting request from the machine holding more to the one holding less while the gap is 2 or more so a tie moves nothing. Some requests stay where they are. A measurement pair that has started, a request that needs one machine, look jobs and interface checks.

The laptop runs on its native resolution. A run over 1920 by 1080 is cut to 1600 by 900 in a window and the cut is noted in the record. Laptop timings only get compared against other laptop timings (performance baseline metrics do not get co-mingled or otherwise meshed).

How this went wrong for a week is on the incident page. [The second machine sat idle](../incidents/second-machine-idle.md).

## One settings file

Every run's result says whether the other slot had a request in progress at any point during it, split into a game and a build.

All launches read from a single settings file and the hash of that file goes into the record for each run. This came after a two-slot "proof" was reported as "pictures alike" when the two in-game trees had very different saved settings. Runs carry their hash information and it's validated against the game's.

## Only one loop is allowed per slot

A second loop next to a live one served requests twice for two hours on Day 14. That is why a new Lead session stops any old loops by stop file, waits for them to exit and only then starts its own. The second "restart drill" on Day 20 cost 25 minutes of runner outage. The procedure at the time said to start loops only if none were serving and the old ones died with the old session.

## Cost

One day, 17 hours went into builds for 72 game runs. [That incident is on the incident page.](../incidents/building-for-72-runs.md)
