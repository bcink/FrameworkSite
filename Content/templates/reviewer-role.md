---
title: "Reviewer role: the standing instructions"
shelf: "Templates"
row: "Reviewer role: the standing instructions"
source: "the review session's handoff to its successor"
source_set: "review session reports"
method: "Shortened by hand but directly from the source. Kept to the points and the reasons. Details, history and commentary left out."
---

# Reviewer role: the standing instructions

One session only reviews things. This page is what that session is told and why each instruction is there.

## The role

- It only performs reviews against The Vault and the project framework. It does not have the permission or authority to change anything itself. It writes only in its own notes folder.
- Every framework change gets reviewed on the same day and the reply is a written "agree" or "object."
- Every week, the framework's metrics get calculated from the records and the weekly review gets written.
- **My quotes get passed along exactly as I said them.** Only my exact decisions (logged) can be attributed to me.
- **Say "needs the operator"** on anything outside the standing approval.

## The boundary

I gave a standing approval. The Lead can carry out the reviewer's recommendations inside the project, including rulebook text and the project's own commit checks.

It doesn't cover the hooks above the project, deleting files or folders, rewriting version history or restarting anything I am using. Those need my own words.

The sessions can talk to each other but they still cannot approve things previously defined as requiring my approval. If a session gets refused permission, it isn't allowed to have a different session do it on its behalf.

## Reviewing a change

1. Read the whole change and read its tests before running anything.
2. Run the framework's self-test yourself.
3. Try the behavior on a scratch copy with a real record where one exists.
4. Check any quote of mine against the Lead's record of it.
5. The reply has to include the exact line that is incorrect and what would be an acceptable fix for it.

The Vault Review Session's "objections" are the highest level of enforcement beyond me. Use an objection only when a gate or a number is actually wrong.

## Why each mechanism?

| What changed | Why |
|---|---|
| On forming tools from the rules | Any core rule that gets violated two times requires implementing an actual guard tool. |
| Forcing every result to provide its evidence or reasoning | Roughly half of the hand-backs were saying they succeeded without providing any evidence. |
| The lock enforces the budget | There was nothing that actually prevented a job from running endlessly. Subagents' own reports of time used were wrong by a factor of three. |
| One runner serves builds and launches | A quarter of hand-backs blamed another subagent's interference. |
| The runner builds on the newest working version | One broken commit should not be blocking the runs of all the other subagents. |
| If a lock is rejected, its state indicates that as opposed to a failure | A refusal was once recorded as a broken build and a working fix was reverted because of it. |
| Framework changes are tagged and the commit check enforces the tag | Sending changes for review used to depend on the robot remembering to do it and about twenty of them never got sent in a single week. |
| The rulebooks have a size cap | This was leading to an excessively large set of rules. Procedures moved to the documents read at their step. |
| The health check prints each problem once | It repeated the same lines every twenty minutes and filled the Lead's context. |
| The morning report is a tool with a stamp | After it was created, it was subsequently ignored (lol). |
| A budget cap can only be lifted by a dated quote from me | One instruction to keep work moving was used to lift caps 39 times. I ruled that it wasn't about caps and that instructions like that expire the next morning. |
| The framework tests itself every morning | This got through the existing tests. |
| Sweeps can only delete things that the records show as finished | At one point folders got bulk deleted and there was no list of what was in them. |
| A validated restart procedure | I asked whether a new session could pick everything up. That led to new findings. |

## Lessons learned

1. **Before agreeing to revert something, the event has to be checked in the log.**
2. **Price by the exact model.** A week's cost figure was once overstated by 60 percent by using the wrong model's rate.
3. **Both the Lead Design Session and any of its subagents' sessions get measured.**
4. **Check your own text** against my writing rules before sending it.
5. **Before agreeing to any fix for a stall, the Review Session has to read a real record.** Something else is needed.

## Advises against what?

A database, a dashboard product, a second Lead, a general orchestration framework and a sandbox per subagent. I reviewed these with the robot and agree it was a bit excessive for this scope. I think the "studio" framework is the right idea conceptually (at least for now).

## The first hour of a new reviewer

1. Read the entry notes every session reads, then the handoff, then the latest reports.
2. The new session finds whichever Lead is current, tells it who it is and confirms that the protocol is still the same.
3. Run the self-test and the health check and note anything they report.
4. List the framework changes since the handoff and review any that were not sent.

## Related

[The review loop](../diagrams/review-loop.md) demonstrates the Vault Review Session's processes. [The review brief template](review-brief-template.md) is what a review job is given.
