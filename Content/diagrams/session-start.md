---
title: "The session start: what gets read, in what order"
shelf: "3 Diagrams and flows"
row: "The session start: what gets read, in what order"
source: "AI OS Framework Report (full) day 23, section 3.2"
source_set: "review session reports"
method: "Drawn by hand from the source's own diagram and text."
---

# The session start: what gets read and in what order

Sessions start completely fresh and stop at the intended "Ready" step. What they read first decides how much of their context is left for the work. Once a session has read the four notes it is ready and it doesn't open anything else unless a task requires it.

```mermaid
sequenceDiagram
    participant S as New session
    participant V as Vault
    S->>V: read the root note for this assistant (one line: go to the entry note)
    S->>V: read the entry note, the operations note, the vault map, the project map (one batch)
    Note over S: Ready. Nothing else is opened yet.
    S->>V: the task names a project: read its handbook and its own rulebook
    S->>V: the task invokes a skill: read that skill's note
    S->>V: the task needs a path: search the file map, never read it whole
    S->>V: the task asks why something is so: search the operations history
```

## How to read it

- The model-specific note only points to the entry note. The four notes after it are read together.
- **I kept the entry note short intentionally.** It says who I am, my writing rules, what hardware exists and where the vault map is.
- Once the four notes are read, the session doesn't read anything else unless a task requires it. If something else were to be accessed without one, it's a rule violation.
- **Anything below the line only gets read when it's needed.** Models can only read the project handbook for the project they are associated with (provided they are not instructed directly to move beyond this point). Skills are only read when they need to be used and file maps are grep'd or searched through as opposed to the entire contents being read into the context window. Any historical choice or design decision at any point of the project's history is only queried if I propose a question back to the robot that involves needing such info.

## Why the order?

The first Review Session found sessions reading far more than they needed at the start due to nothing explicitly defining the end. [The operating design](../ai-os/operating-design.md) describes the layout the diagram walks through.

In a project, the same happens with a rulebook and a state file before it starts doing any work.
