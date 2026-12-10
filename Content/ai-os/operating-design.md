---
title: "Operating design: how a session starts and what it reads"
shelf: "1 The AI OS"
row: "Operating design: how a session starts and what it reads"
source: "CLAUDE (vault root note); Operations; Vault Map"
source_set: "vault notes"
method: "Written by hand from the sources. Machine, account and host details left out. Rules are kept in their order."
---

# Operating design: how a session starts and what it reads

The AI OS is a folder of plain text notes I call "The Vault." Every AI session starts in that folder, whatever project it is about to work on. These tell the model key things I want it to know about me, the environment, project locations and what they cannot do. This can be leveraged by any LLM out there but your success is going to depend entirely on the model's capabilities. The design is written so that any assistant can pick up any project strictly from The Vault.

## The beginning of a session

Models only read the initial notes.

1. "The operator note" which tells the model a few things I want it to know about me, how I want a few things written and a breakdown of the hardware specs it's able to leverage so it knows what its tooling capabilities are from a hardware standpoint.
2. **The operations note.** How the environment runs. The hardware, the locations, how it gets around and how things are safeguarded.
3. **The vault map.** The model's manual for getting around. Lists the other maps.
4. **The project map.** Every project with a one-line description and location with a link to their handbooks.

A model-specific note is at the top. Each assistant vendor gets one. The first line says to go to the operator note. This segments the models works.

## Ready rule

The model note defines what "ready to work" means

- A session is ready after the four notes. They only open something else when a task would require them to.
- A project's handbook and its rule file only for the project named in the task.
- Skill notes are only invoked when the skill is involved. The skill map and the tool map are only used when looking for a skill or a tool.
- File maps are never read whole to minimize context window waste but are rather grep'd or searched through instead.
- Operations history is only referenced when searching for why something is set up the way it is.

This rule exists because of concerning measurements. The first review session on Day 0 found a session spent 26,600 tokens "getting ready," of which the mandatory chain was about 7,000. The rest of it was the result of the agents continuing to read deeper into other areas of the Vault that were unnecessary, which was a clear sign that a stoppage had to be put in somewhere.

## Where things belong

| Place | Holds | Rule |
|---|---|---|
| The Vault | The operator note, the maps, the skills, the history and every project in its own folder | Only project files and vault notes. Each project has a handbook and a file map. Code is kept in version control. |
| The scratch area | Everything else an assistant produces or collects. Downloads, exports, one-off scripts, drafts, analysis output | Scratch must always be outside the working project folder. Anything in scratch is sorted by date/topic and its contents should only contain files that baby agents are actively working on OR pending my confirmation that's its proper. Nothing in a project is allowed to depend on a file here. If something is important, it is moved into the project folder and noted in that project's handbook. |

## Sessions and elevated work

- All sessions run on my main desktop and get started from inside The Vault folder. This way the entry notes load and the robot is working right where the files are. I drive them remotely from a laptop or a phone.
- The desktop is set up to stay available.
- Nothing is given administrator access.

## Session Continuity

A new session from any model is able to pick up any project strictly from The Vault.

- The model starts at the operator note, reads the vault map, then the project's handbook.
- When a project changes, update its handbook (what changed, current state, open items) and its file map in the same session.
- Record changes to the environment in the operations note.

## Scrubbed data

Hostnames, addresses, hardware, user accounts, key names and the layout of the bulk storage disk are in the source notes and are not published.
