---
title: "Skills: new project, close-out, deploy, file map"
shelf: "1 The AI OS"
row: "Skills: new project, close-out, deploy, file map"
source: "New Project; Session Close-out; Website Deploy; Project Filemap"
source_set: "vault skill notes"
method: "Written by hand from the sources. Steps are kept in their order. Hosts, paths, account names and site names left out."
---

# Skills: new project, close-out, deploy, file map

A skill is just a procedure that I had written down one time as a note in The Vault. Any model can read the note and the note is always what gets followed. There are no model-specific limitations. Any model can start at the top.

## New project

Start a new project the same way every time so it can be found and continued strictly from The Vault. It applies when something will last longer than one session. One-off checks go in the scratch area instead. If one of those becomes important later, it is promoted with this skill.

1. **Name it.** A short folder name, which also becomes the repo name, and a one-line purpose.
2. **Folder.** One folder under The Vault's projects. Code goes in a subfolder. The handbook and the file map stay in the project root.
3. **Handbook.** This is written so that somebody without access to any of the AI session history can follow it. It covers what it is and why it exists, status at a glance with a date, where it is located, access and connections (where secrets are kept and never their values), how it works, a run, build and deploy runbook, locked decisions, rules, open items and the repo. The handbook stays under about 10 KB. The dated log goes in a separate history file that the handbook links.
4. **Ignore file.** Copied from a vault template that already excludes secrets, session archives, dependencies and build output, then extended for the project.
5. **File map.** Created with the layout below and filled by the sync script.
6. **Project map.** One line with the purpose and one sub-line with the location and the handbook link.
7. **Version control.** There is a pass for secrets so they don't get staged. Then the first commit and a private repo. Confirm that it is private and that the remote matches the local head.
8. **Repo section.** The link goes into the handbook. Commit and push.
9. **Report** to me with the folder, the repo and anything left open.

The only exceptions to files outside the project vault are secrets and third-party downloads. These are referenced by location.

## Session close-out

Before a work session ends, leave every changed project so the next session (any model, any machine) can pick it up strictly from The Vault. It applies when I say the session is done or move to a different project, and any time a project's files, behavior, deployment or open items changed.

For each changed project:

1. **File map.** Run the sync script. New files made by me or a model are added. Third-party, downloaded, generated or test files get an ignore line instead. This gets repeated until the report comes back with 0 dead and 0 new.
2. **Handbook.** Changed items with dates, current items and pending items. A project with a state file gets it rewritten to say what is next.
3. **Secrets check.** The list of changed files can't show any secret files or a session archive. If one appears, fix the ignore file first.
4. **Commit and push.** Then confirm the remote head equals the local head.
5. **Vault notes.** Environment changes go in the operations note. A project created or deleted goes in the project map.
6. The report back to me is only a few lines covering the changes, what got pushed and anything still pending.

All completions include a file map update pass.

## Website deploy

I call putting anything on a live server a "go-live." It uses the same steps each time and I have to give an explicit final "go" before anything gets uploaded. That includes a small upload just to test something.

1. Everything gets built and checked on the local machine first and it has to be built from the sources. If a project has a build step, the built files don't get edited by hand. Preview locally or as a private page.
2. **Diff against live.** List exactly what will change. That is added, changed and removed files with sizes.
3. **Plan to me.** Current file map state with the intended change and it must be accompanied with its backout or revert commands and then it takes no further action until I initiate it.
4. **Upload** after the "go." Media and assets go first, then pages and server configuration last. Config changes are done through merges and not overwrites.
5. After the upload, every file gets hash-compared against the local copy, the response headers get checked and the main flows get run through in a real browser.
6. **Record.** In the project handbook with the date, what went live, the rollback command and anything odd. Then run the close-out.

Unless the site is completely down, the robot has to tell me before it rolls anything back.

This is reinforced by a guard. A script that runs before every shell command forces an approval prompt for any command that touches a live server, its keys or a deploy script. It does this even when the session is otherwise allowed to act without asking. It seems that rules are open to interpretation thanks to the interpretation of certain words so they really need to work in conjunction with guards, no question. [The guards are described separately.](hooks.md)

## Project file map

Every project keeps one file that links to every file created by me or by a model in that project. The notes app has a graph view and this is what connects each project's files together in it (otherwise they just show up as a bunch of loose dots).

- Creating a file, adding it to the file map, renaming, moving, updating, deleting links. Changes have a validation step so ensure the file map matches the actual folder structure.
- This includes any file that I or a model created, regardless of type (code, scripts, configs, documents, images, renders, data).
- **Exclude** dependencies and anything installed, generated or copied in from a third party. That covers dependency folders, version control and tool state, build output, lock files, logs and third-party code. Anything that references a secret can ONLY reference the secret location and not include contents.
- **Links** use the full path from The Vault root because many projects share file names.
- **Layout** is a heading per folder in folder order with one line per file and an optional one-line purpose.

The sync script reports links to files that no longer exist and project files the map doesn't list yet. It can fix both. It takes the project's files from version control so the ignore file already keeps dependencies and build output out.
