---
title: "The review loop: same-day verdicts and the weekly review"
shelf: "3 Diagrams and flows"
row: "The review loop: same-day verdicts and the weekly review"
source: "AI OS Framework Report (full) day 23, sections 8.1, 8.2 and 8.3; Bearly Week-Four Review, days 22 to 28 (day 28)"
source_set: "review session reports"
method: "Generated from the source's diagram and text. Every figure checked against it."
---

# The review loop: same-day verdicts and the weekly review

The Review Session has two scheduled tasks. Every day it reviews and validates framework changes. Once a week it reads the whole week's records and reports the numbers. It makes recommendations only. No project files are written to. Again, it only agrees or objects.

```mermaid
flowchart TB
    subgraph Daily["Every framework change, the same day"]
        C["A change to a tool or a rulebook, self-test green"] --> H["The lead sends it, with the operator's words if any"]
        H --> R["Review session: read the whole change, read the tests first, check the quote, try it on a scratch copy"]
        R --> V{"Verdict"}
        V -- agree --> K["Stands"]
        V -- "agree with notes" --> N["Notes fixed later and reported closed"]
        V -- object --> B["Blocks until fixed"]
        N --> H
        B --> H
    end
    subgraph Weekly["Once a week"]
        J["Every job record, lock log and review note of the week"] --> W["Weekly review"]
        W --> T["The table: this week against last week"]
        W --> F["Findings, including what got worse and the review's own misses"]
        W --> Q["Questions that need the operator's yes"]
    end
    K -.-> J
    F -.->|"a finding becomes a proposed rule or tool"| C
```

## Daily reviews

For any change, the Review Session reads the whole thing and the tests before running anything. It checks any quote of mine against the Lead's logs and tries the change on a scratch copy first.

- **Agree.** The change stands.
- **Agree with notes.** The notes go into a later change and the Lead reports them closed.
- **Object.** The change is blocked until fixed. Nothing uses it until resolved.

In practice, there were 9 objections to framework changes on week 3, which were all resolved the same day.

## Looks for what?

7 / 9 were the same type of fault. It was a number or a check that describes something other than what it claims. It now looks for the 5 below in every change:

1. A check that passes without having checked.
2. A check changed with no test of the change.
3. A rule kept by habit and not by a tool.
4. A fix applied to some of the places that needed it.
5. A test that touches a real place outside its temporary folder.

Self-tests pass all. The catch is someone reading the record against the real thing.

## Weekly reviews

Every week, the Review Session reads every record and responds to one question "What is the unit of work and what does each unit pay that could be shared?" It then finds out what improved and what didn't (or got worse) from an overall workflow and framework perspective. Baby steps towards recursive self improvement I guess.

## Limits

I've noticed that one reviewer reading every framework change doesn't scale tremendously well past about 15/day. In week four there were 150 of those changes and 42 of them were on one day (sometimes more time needs to be spent to ensure the workflow is sound rather than being able to focus on the work itself - a necessary trade-off). My one-lane rule for tool work came in that week.

## Related

[The Review Session's standing instructions](../templates/reviewer-role.md) are in the templates. [An incident where the daily clock caught what the tests didn't](../incidents/tests-passed-tool-wrong.md) is on the incident page.
