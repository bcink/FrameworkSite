---
title: "The lock: who may launch the game, and when"
shelf: "3 Diagrams and flows"
row: "The lock: who may launch the game, and when"
source: "AI OS Framework Report (full) day 23, section 6.3"
source_set: "review session reports"
method: "Generated from the source's list of contracts. Every figure checked against it. The order of the checks is the page's own arrangement."
---

# The lock: who can launch the game and when

Every game launch from a baby agent goes through these questions. A "no" at any of them is a refusal with a logged reason. The order shown is this page's arrangement of the lock's rules and not the order of the code.

```mermaid
flowchart TB
    A["A request to take the lock or run the game"] --> O{"Is the operator testing or playing?"}
    O -- yes --> X1["Refused. A flag older than six hours still refuses until the lead confirms with him"]
    O -- no --> N{"Is the name a queued or running job code?"}
    N -- no --> X2["Refused, unless the lead overrides with a logged reason"]
    N -- yes --> BG{"Past the job's budget?"}
    BG -- "past 1.0 times" --> X3["Refused: commit and hand back"]
    BG -- "past 1.5 times" --> X4["Refused: hand back now"]
    BG -- no --> RS{"Is a runner serving, and is this a builder's own run?"}
    RS -- yes --> X5["Refused: ask the runner for the run"]
    RS -- no --> E{"Does the run have a time limit, and is it in the foreground?"}
    E -- no --> X6["Refused"]
    E -- yes --> ST{"Is the build stale, or is another agent's uncommitted file in the tree?"}
    ST -- yes --> X7["Refused, with the file or library named"]
    ST -- no --> GO["Launch. The process is recorded and waited on"]
    GO --> TL{"Time limit reached?"}
    TL -- yes --> K["The lock ends the whole process tree and records it"]
    TL -- no --> F["The run ends by itself. The hold is released"]
```

## How to read it

- **My question comes first.** While my "state" says testing or playing, nothing a subagent asks for is allowed to use the computer.
- **The name carries the limits.** The budget, the cap and the runner rule all key on the job code. This is why a stray name is refused before anything else is looked at.
- **Commits are never blocked.** These refusals are around using the computer. A subagent over budget can always save its work.
- **A run always ends.** Either it finishes or the lock ends it at the time limit. From Day 21 to Day 28, the time limit ended a run 101 times.

## Other

A hold whose owner is gone releases itself after 20 minutes and one older than 15 minutes is logged for the Lead Session. A measuring request puts a performance hold on top of everything. These are described on [the game lock and the performance hold](../tools/game-lock.md).
