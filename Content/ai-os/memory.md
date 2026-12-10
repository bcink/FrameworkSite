---
title: "Memory and what does or doesn't get kept between sessions"
shelf: "1 The AI OS"
row: "Memory and what does or doesn't get kept between sessions"
source: "CLAUDE (vault root note); MEMORY (the assistant's memory index); AI OS and Bearly Framework Review day 0"
source_set: "vault notes"
method: "Written by hand from the sources. The memory entries are described by kind and not quoted because they name sessions and private details."
---

# Memory and what does or doesn't get kept between sessions

The model has a small file memory of its own. It is an index that loads into every session and one short file per "remembered fact." The Vault limits is usage. "Memory" is for the few things that are true across projects and that no repo records. All other data is inside the repo so any model can access it.

## The rule

The memory index (Day 0, after the first review session):

- All rules are in the project itself and never in context memory.
- For the game project, read its rulebook and then its state file before any work. New rules go into the rulebook, the agent rules or the decisions record. These are not just in the context-window.
- My writing rules are in the operator note.
- For a project, read the handbook named in the project map.
- "Memory" is only for my preferences that apply to all projects and for the rules on which session does what. If something only applies to one project, it gets put in that project's own files.

## What is in it

On Day 26, the index had eight entries besides that instruction.

- **Which session does which work.** For example, website work goes to the website session and the other sessions stay in-line by handing findings over instead of editing the site if such co-mingling is necessary.
- **How to work with me.** For example, if I mention a file without naming it, confirm which file before opening it.
- **Standing approvals** are recorded with their limits. For example, the Review Session's recommendations are approved in advance so they are implemented and the diffs are sent to it by hash.
- **Where a long-running role keeps its handoff.** These are strictly location details and not instructions to read the contents of those locations.
- Note a session stop can cause a message cut-off. Always check that it arrived and resend.
- **One parked idea** marked as waiting for me to bring it up.

Every entry gets one line in the index that links to its own file. The index doesn't hold any of the actual content.

## Why small?

The first Review Session on Day 0 measured what the memory had turned into before this rule.

- The index was 8,800 bytes and held 55 "memories." 39 of them were rules of the game project that repeated what that project's rulebook already said. Several had outdated values.
- The memory bodies came to 99,000 bytes.
- The index is loaded regardless of the project being worked on.

The Review Session recommended deleting the duplicates and keeping only the pointer ("read the rulebook and the state file first") and the few preferences that aren't repo rules. On Day 26, the index was stable at 1,840 bytes.

## Save what?

- All project rules go in a single rules file within their respective project folder and it must be dated.
- All of my decisions across the length of the project, quoted.
- Anything that is finished. Version control already has the commits, merges and review outcomes.
- All things the repo maintains.
- **Session transcripts.** These stay out of version control and are archived per project.

## Where is memory?

The model keeps its memory per starting folder outside The Vault. Every session starts in The Vault folder so there is one memory for all of them. The exact location is in the model-specific note and is scrubbed.
