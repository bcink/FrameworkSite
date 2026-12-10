---
title: "The game lock and the performance hold"
shelf: "5 Tools and guards"
row: "The game lock and the performance hold"
source: "AI OS Framework Report (full) day 23, sections 5.6 and 6.3; the guard counts of the rule situation review (day 28)"
source_set: "review session reports"
method: "Written by hand from the sources. Every figure checked against them. The tool's file name and source left out."
---

# The game lock and the performance hold

One game slot is assigned per agent unless I am performing testing. This keeps the tools in check. Any time a subagent launches the game, it has to go through the lock.

## Does what?

The lock has five commands. Take a hold and wait for it, release it, run a launch command under a hold, show the status and check whether a run would be allowed without launching anything.

When there is a run, the lock logs the process and waits on it in the foreground. If it reaches the time limit, the lock kills the entire process tree.

## Refuses what?

| It refuses | Why |
|---|---|
| A name that isn't a queued or running job code | A stray name could get by budgets, caps and runner rules. The Lead can override with a logged reason. |
| A take or a run past the job's budget | Past 1.0 times the budget it refuses with a message to commit and hand back. Past 1.5 times it refuses with a message to hand back now. Committing is allowed. Budget clocks begin at the time of initiation. |
| A run with no end | A run has to have a time limit. The job's type gives the default. |
| A take or a run in the background | The hook refuses it. |
| A run on a stale build | A core library older than its sources or a game module older than the libraries. |
| A run over another subagent's work | Another subagent's modified file in the tree unless it is already compiled in or its owner has claimed it. |
| A script with an unbounded real-time stretch | The run would have no known length. |
| A builder's own run while the runner is serving | That run gets sent through the runner so that all runs are happening on a build we know about. |
| Anything while I am testing or playing | See below. |
| A link from a working copy into the main tree | Added after a data loss. [The incident is on the incident shelf.](../incidents/data-loss-six-hours.md) |

All refusals get logged along with the reason. The exit codes are documented and don't change since other tools depend on them.

## My testing takes priority

If my state flag is set to testing or playing, all takes and runs get refused. A flag older than six hours is marked stale and still refuses until the Lead has confirmed with me.

## Orphaned holds

A hold whose owner's shell and processes are gone releases itself after 20 minutes. A hold older than 15 minutes is logged for the Lead. Anything that is held by an agent that is still active does not get touched by anything else.

On Day 28, a game slot waited on its own leftover lock. [That incident has its own page.](../../incident.html)

## The performance hold

This enforces clean performance baseline metrics by ensuring that nothing else is actively using the computer (such as me testing the game myself, or doing something on the side, or something else is using the game or rendering or whatever it is). A measuring request writes a performance hold as soon as it starts to wait.

While the hold stands:

- The serve loops claim no new requests.
- A new game in either slot waits up to 15 minutes. After that a runner request goes back to the front of the queue and fails only after 6 requeues.
- Compiles and the project's heavy tools wait.

The measuring run starts once no game runs in the other slot and no engine compile is running. It records the processor load and the compiler processes at its start and waits at most 45 minutes. Whenever a run ends, the hold is lifted. A hold has a maximum age. Past that it is ignored and logged once. The health check prints a problem for one older than 30 minutes. The Lead clears it with a logged command. Nobody is allowed to just delete the file.

The hand-back checker then refuses any memory or performance number quoted from a run that shared the machine or that started above 50 percent processor load or with compiler processes running.

## Fired how often?

From Day 21 to Day 28, the tools' logs show these counts for the guards that are in or next to the lock.

| Guard | Fired |
|---|---:|
| A run ended at its time limit | 101 |
| A job refused past 1.5 times its budget | 43 |
| A run request with no end refused | 15 |
| A run on a stale build refused | 4 |

The operator-state refusal wasn't counted yet that week.

## One usage rule

Lock commands cannot be piped or wrapped. A pipe once ended the runner and resulted in a game playing on an infinite loop.
