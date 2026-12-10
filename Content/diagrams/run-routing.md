---
title: "How a run is routed between two machines"
shelf: "3 Diagrams and flows"
row: "How a run is routed between two machines"
source: "AI OS Framework Report (full) day 23, sections 5.5 and 5.6"
source_set: "review session reports"
method: "Generated from the source's own diagram and text. Every figure checked against it."
---

# How a run is routed between two machines

A builder never launches the game. It files a request and the request goes to one of three slots. This is the path it takes.

```mermaid
flowchart TB
    A["Builder files a run request: job code, time limit, arguments"] --> Q["Requests wait in order"]
    Q --> T{"Tied to one machine?"}
    T -- "yes: a started measurement pair, a look job, an interface check, a one-machine request" --> D
    T -- no --> B{"Gap of 2 or more between the machines?"}
    B -- "no: it stays" --> D["Desktop, primary"]
    B -- "yes: moved to the one holding less" --> L["Laptop, overflow: one slot"]
    D --> S1["Slot 1: own build tree and lock"]
    D --> S2["Slot 2: own build tree and lock"]
    S1 --> R["Serve loop: build the head, run under the lock in the job's name"]
    S2 --> R
    L --> R
    R --> G{"Did the head build?"}
    G -- yes --> OK["Run. Result written to the job's record with the commit that ran"]
    G -- "no: red" --> LG["Run on the newest commit that did build, and say so in the record"]
    M["A measuring request"] -.-> H["Performance hold on that machine"]
    H -.->|"loops claim nothing; new games and compiles wait"| D
```

## How it works

- **The desktop takes the first 2 active working jobs and anything tertiary goes to the laptop.** A job's runs go to the desktop by default. The laptop takes what would otherwise wait.
- **The rebalancer moves a waiting request** from the machine with more to the one with less while the gap is 2 or more.
- **Some requests never move.** A measurement pair that has started, a request that needs one machine, look jobs and interface checks.
- **Each slot builds for itself.** Two slots on the desktop and one on the laptop each have their own build tree and their own lock.
- **Red isn't a stop.** If the head doesn't build, the loop serves the request on the newest commit that did and the record says which one.
- **A measuring run clears the machine first.** The dotted lines are the performance hold. While it stands, the loops on that machine claim nothing.

## Known potential issues

The "tied to one machine" branch needs monitored. For one week, most requests bypassed it and [the second machine sat idle](../incidents/second-machine-idle.md).

The tools behind the boxes are described on [the run queue and the serve loops](../tools/run-queue.md) and [the game lock and the performance hold](../tools/game-lock.md).
