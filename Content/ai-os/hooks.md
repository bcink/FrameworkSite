---
title: "Hooks (gates before every single tool call)"
shelf: "1 The AI OS"
row: "Hooks (gates before every single tool call)"
source: "CLAUDE (vault root note), the guardrails paragraph"
source_set: "vault notes"
method: "Written by hand from the source. One entry per gate with dates as recorded. Hostnames and file paths left out."
---

# Hooks (gates before every single tool call)
A hook is a script the model's harness runs before a tool call is allowed. This is a mandatory stop. The vault uses hooks to "enforce" what must be the strictest sets of rules.

The gates below are "before tool use" hooks. Since Day 0, one dispatcher script runs them in a single process. It doesn't change rules and it avoids starting a new process for each one.

## The gates

| Gate | Since | What it does |
|---|---|---|
| Deploy gate | Before Bearly | Forces an approval prompt for any command that touches a live web server, its keys or a deploy script. One multiplayer test deploy script of the game project is excepted by name. |
| Em dash check | Before Bearly | Warns when an edit inside the vault adds an em dash. My writing rules don't allow them. |
| Game lock gate | Before Bearly | Blocks deleting the game lock folder and blocks game engine builds and launches unless a lock is held through the project's lock tool. It also blocks any launch that renders off screen. |
| | Day 6 | Extended. It blocks any engine launch or build whose project path is not an absolute path inside the game project. One terrain lab harness is exempt because it launches no game. |
| | Day 14 | This was corrected so the text scans only look at a script's code (comments and documentation strings get skipped). Before this, it refused a tool because its documentation mentioned a packaging script. |
| Asset guard gate | Before Day 1 | Blocks writes to the protected source-asset paths listed in a file the game project keeps. |
| Wait loop gate | Day 0 | Refuses a shell wait loop that sleeps with no time limit. The loop must be wrapped in a timeout or count down. |
| Brief phrase gate | Day 0 | Refuses a subagent brief that says my game is open or that I am playing. |
| Dispatch gate | Day 0 | Refuses a subagent dispatch that the project's attempt gate refuses. That means a second try on an item without a picture sent to me or a review job, and a third try without a finished review by the strongest model. It also refuses builders while my "state" flag says I am testing or playing. |

The dispatch gate also has an allow list of read-only version control and file listing commands so those never prompt.

## Gates how?

- **It seems that rules are open to interpretation thanks to the interpretation of certain words so they really need to work in conjunction with guards, no question.** Every gate is enforcing a rule that is also written in a place the session is going to read.
- Sessions are told not to work around a refusal. The incident on this site about a fix that never fired was found because a lead reported a refused command instead of working around it.
- Any time a gate would be altered required my direct confirmation.

## What was scrubbed

The hostnames the deploy gate matches, the paths of the hook scripts and the settings file that wires them in.
