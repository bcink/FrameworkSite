---
title: "Rule changes"
shelf: "3 Diagrams and flows"
row: "Rule changes"
source: "AI OS Framework Report (full) day 23, sections 8 and 8.1"
source_set: "review session reports"
method: "Drawn by hand from the source's two diagrams and text. Every figure checked against it."
---

# Rule changes

I define the rules and clarify enforcement with the Review Session.

```mermaid
flowchart TB
    P["A session proposes a rule, with its reason"] --> W{"The operator's yes?"}
    W -- no --> Z["It is not a rule"]
    W -- yes --> D["Decisions record: his words, dated, with the question they answered"]
    D --> R["The rule is written in its one home: lead rulebook, agent rules, or a domain guide"]
    R --> E{"Is its enforcement named?"}
    E -- yes --> M["Mechanical: a hook, a lock refusal, a template field or a script"]
    E -- no --> A["Advisory: where it is written, and what a breach looks like in the records"]
    M --> C["Commit, with the self-test green"]
    A --> C
    C --> H["The lead sends the commit to the review session, with the operator's words"]
    H --> V{"Verdict, the same day"}
    V -- agree --> K["It stands"]
    V -- "agree with notes" --> N["Notes are fixed in a later commit and reported closed"]
    V -- object --> B["Blocked: fixed before anything rests on it"]
    N --> H
    B --> H
    A -.-> WR["Weekly rule review prints the week's breaches"]
    WR -.->|"broken again"| PR["Promoted: enforcement is drafted and lands as code"]
    PR -.-> M
```

## How to read it

- **Planning can happen autonomously but any action or rule change requires my explicit confirmation.** All of my decisions get recorded along with the original question (audit yourself).
- Anything that would otherwise normally contain a rule itself, must only be a pointer back to the full rules document.
- **Every rule has to list how it gets enforced or else it gets put in the advisory table.** All rules must have both, but can be blocked by an objection.
- On the robot's suggestion, there are now "advisory rules" that log what would have broken so that these can be added into the weekly reviews. Any core rule that gets violated two times requires implementing an actual guard tool.
- All changes go through the Review Session promptly.

## Habits

1. **All changes get validated through the historical data and event logs.**
2. **All escapes are logged.** Any of the following are forced to include a reason: Closing a job without a check, queueing something without an associated item, exceeding budget or overriding a lock.
3. **The rulebooks are capped in size.** Generally speaking, old rules get replaced with new ones.

## Related

[The Lead's rulebook](../framework/lead-rulebook.md) and [the agent rules](../framework/agent-rules.md). [The decisions page](../framework/decisions.md) describes the record of my words.
