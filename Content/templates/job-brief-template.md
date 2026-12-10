---
title: "Job brief templates: the bug brief and the batch brief"
shelf: "Templates"
row: "Job brief template"
source: "Bug brief; Batch brief"
source_set: "project framework brief templates"
method: "Scripted scrubbing pass. Wording otherwise taken directly from the project files."
---
# Bug brief: reproduce first

Template for a job on a bug the operator reported (framework review day 0, item A4: 85 hand-backs said "not reproduced", and several fixed something else before reproducing). Copy to a per-item project file, fill the angle brackets, add with `--item <slug>` so the attempt gate counts it. On the second "not reproduced" or "cause not found" for the same item, the lead adds a review job for a Fable investigator (the Review brief document, item J32) instead of a third builder.

**Notes block (RETEST2, day 21, RETEST1 causes 1 and 2):** carry each of his notes as a numbered line under `Notes:`; `[handback check tool] --job` refuses a hand-back that answers fewer, and reads the word list below (one line, comma separated stems, matched at a word start) to tell a motion note. Remove the angle-bracket lines you do not use.

Motion words: drop, snap, jerk, pop, leg, deploy, retract, open, fold, play, move, hover, flicker, jitter, chop, smooth, jump, stutter, glitch, bounce, spin, wobble, shake, slide, lag, teleport, clip, transition, animat, fall, float

---

# <CODE>: <what the operator saw, in five words>

The operator, <date>: "<his words, verbatim>". Picture: a project folder (if he sent one). Read the Agent Rules document. Budget <N> minutes. Lock name <CODE>. Claim your files. Type <type>.

Notes:
1. <one of his notes, verbatim, one per line; every note he gave on this item, the earlier rounds' too>
2. <the next note>

**Step 1, reproduce, before any edit.** Where he saw it (asked of him, never assumed: the operator, day 1): <single player or shared game; if shared, host or client and online lobby or LAN>; <mode: Career, Science, Sandbox or Reputation>; <build: editor or package id>; <scene, save, keys>. Reproduce in that same game and mode. Reproduce it headless if the code allows (a SimCore case) or in one launch with the shortest scene that shows it, with a shot or a log line that proves the bug is there. If you cannot reproduce it in <N> minutes: stop, write the hand-back with Result blocked, Seen in game no, and in Questions the exact things only the operator can tell you (the scene, the steps, the build id, what else was on). Do not fix anything else and do not guess at a cause.

**Step 2, cause.** Name the line or the data that makes it happen, with the evidence (the log line, the number, the shot). A fix without a named cause is a guess: say so if that is all you have, and stop there with Result partial.

**Step 3, fix and prove.** The smallest change at the cause. Prove it with the same reproduction, before and after (two shots or two log lines). The SimCore cases for the code you touched. Wiki page if a player would notice.

**Hand-back** in the seven lines (a per-item project file, `[handback check tool] --job <CODE>`); Seen in game yes with the after shot, or no and why. Add a `Notes:` line answering every note by number (`Notes: 1 seen <path>; 2 not fixed`). A note about motion (any word below) is proved by an every-frame strip, not stills: `Result: done` needs `Motion: <strip path> frames <a> to <b>, every frame`, spanning the whole event he named; a note the list catches that is not motion is marked in the Notes line (`3 not motion: <why>`), which the check logs.


# <CODE>: <area> fixes in one batch

Test tag: <the tag the items share>

Items (each item's own brief is its spec; its single-job budget and steps no longer apply): a per-item project file (<one line>), a per-item project file (<one line>), ... At most four items and 90 minutes (Decisions day 26, batching standing). SimCore items batch apart from game code. Claim every file the items change. Budget <min>. <model>.

How a batch works (the operator, day 26):
1. Read every item's brief. Make ALL the changes first, item by item, without building between them. Reproduce-first still holds where a brief says so, by reading code and logs, not a game run per item.
2. ONE compile (`[game lock tool] build`, or the SimCore build for SimCore items). Fix compile errors and build again until green. An item that still breaks the build after one fix round is taken out (its change backed out of the tree) and reported; the rest go on.
3. ONE test run (or as few as the scenes force) that checks every item: chain the scenes and timed commands so one launch covers several items. Look at every shot yourself. Runs may go to the laptop when the desktop is busy; the runner decides.
4. Each item: works or does not work, with the shot or log line.
5. Fix everything that did not work, all at once; ONE more compile; ONE retest of only those items. Still failing after that: stop and report it; no third round.
6. One commit per item (so one can be taken back alone), by pathspec, pushed as it is proven. Wiki lines with the items players notice.

Hand-back in the seven lines (a per-item project file, `[handback check tool] --job <CODE>`) with a table: item, works or not, the shot or log line. HUD items carry the hud overlap check tool HUD check line. History: a line in each item's a per-item project file. Look changes are approved by the operator before any package. A failed item counts one attempt on that item only. No em dashes. Read the Agent Rules document and the Test Tags document.
