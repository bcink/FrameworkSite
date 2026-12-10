# The Bearly Method

A verification-centric method to run many AI agents on one large project.

This repository holds the text of the site and the small tools that build it. The method was worked out while building one game, Bearly Aerospace, with a lead session, builders, runners and a reviewer that can read everything and edit nothing.

## What is here

| Path | Holds |
|---|---|
| `Content/` | The pages, one Markdown file each, with a header naming where the text came from. `library.json` lists the shelves; `figures.json` records every number shown on the designed pages, with its definition and its window. |
| `Website/templates/` | The five designed pages and the stylesheet. |
| `Website/site.json` | The site's name, tagline, licence and outside links. |
| `Website/vendor/` | The fonts and the diagram script, served with the site so it loads nothing from elsewhere. Their sources and licences are in its README. |
| `Tools/` | `build_site.py` builds the site and checks every link. `check_clean.py` checks the text before it is published. `clean.py` is the scripted pass that prepared some pages from working documents; it needs material that is not in this repository, and `Content/` already holds its output. |

## Build it

Python 3, standard library only.

```
python Tools/build_site.py
```

The site is written to `Website/site/`. Open `index.html`.

## What the text leaves out

The pages describe a working setup, so they were cleaned before publishing. `Tools/check_clean.py` enforces the rules:

- no personal names, email addresses, machine names, local paths, addresses or keys;
- no session or run identifiers and no commit hashes;
- project file names are described, not named;
- dates are day numbers, not calendar dates;
- every number on a designed page has an entry in the figure ledger.

Placeholders in square brackets, such as `[time]` or `[SESSION ID]`, mark where something was taken out.

## Licence

The text is under CC BY 4.0.
