---
title: "The four maps: vault, projects, skills, tools"
shelf: "1 The AI OS"
row: "The four maps: vault, projects, skills, tools"
source: "Vault Map; Project Map; Skill Map; Tool Map"
source_set: "vault notes"
method: "Written by hand from the sources. The project and tool entries are described, not listed, because they name hosts and private details"
---

# The four maps: vault, projects, skills, tools

Four short notes are the index of the whole vault. Each is a list of one-line entries with a link, so a session can find something without needing to read it.

## Vault map

The manual for getting around. It is a handful of lines and is marked "should not be edited." It points to the following:

- the operator note (who I am and how to work with me),
- the operations note (machines, folders, sessions and admin access, continuity),
- the skill map and the project map,
- the model-specific root note, which must sit at the top.

## Project map

Every working project. Its own rule is written at the top. An assistant must only update the list when a project is created or deleted.

Every entry has these two lines:

```text
- <project name> - <one line: what it is>
    - <kind>: <where it lives> (<state in a few words>). Handbook: <link to the project's handbook>
```

The map's entries are not reproduced here because they have private detail. These are formatted with "purpose," "location," and a ref to the handbook.

## Skill map

The skills any model can use. A skill is a procedure written once as a vault note, which acts as a source of truth. A model-specific entry point (like a slash command) only points to that note.

| Skill | What it is for |
|---|---|
| Project file map | Every project keeps one file that links to every file a person or an assistant created and it can't have dependencies. A script keeps it in sync. |
| New project | Start a project the standard way by creating a folder, handbook, file map, ignore file, project map entry, private repo. |
| Session close-out | Before a session ends, sync file maps, update handbooks, check for secrets, commit and push every changed project. |
| Website deploy | Go-lives for any public site. Diff, my explicit "go," and it uploads, verifies, records. |

A 5th entry has rules for sessions that use one installed "creative tool." It read its front page and recipe first, prefers command line and it records every verified command.

[The skills themselves are described separately.](skills.md)

## Tool map

Any third-party tool installed for AI work. Each tool has its own note with where it is located, how to interface with it, the account or license it uses and how to rebuild or remove it. Full application installs stay outside the vault as regular apps on the machine. The map has a rule that an assistant adds a line when it installs a tool and removes the line when the tool is uninstalled.

On Day 21, there were five installed tools (an image-to-3D model generator, a video and audio command-line tool, a terrain generator, a scripting language runtime and a build toolchain) and two online services.

## What was scrubbed

Names, hosts, addresses, install paths and account details.
