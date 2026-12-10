---
title: "Test tags: how each kind of job proves itself"
shelf: "2 The project framework"
row: "Test tags: how each kind of job proves itself"
source: "Test Tags"
source_set: "project framework documents"
method: "Scripted scrubbing pass. Wording otherwise taken directly from the project files."
---
# Test tags

Every job carries one test tag called out in its brief (the operator, day 26, on Vault Review's test waste review; Decisions day 26). The tag says how the job proves its work and follow its path. The job's "--type" still names the subject (flight, ui, look). The tag names the test.

If a squirmy baby agent wants to start a job that fits no tag, or provides a real reason to leave its tag's path, it goes directly to the Vault Review session before the job is briefed or the path is left.

| Tag | Used for | The test path |
|---|---|---|
| headless | SimCore physics, logic, numbers | A SimCore test case. No game run until it passes. One game run at the end only if something is drawn. |
| intermittent | Any fault that shows 1 run in N | Headless loop first. A game run only after the headless loop fails to reproduce it. |
| data | Part files, tuning, craft, wiki | Data checks, then one run on the build that already exists. No compile. |
| hud | HUD drawing | One compile, the overlap check, one shot scene. |
| look | Models, poses, camera, materials | Blender sheet for models. One game shot run. Dials before tuning. |
| script | Timed scenes with keys or commands | The key or command line is proven on the existing build before any code is written. |
| editor | Vehicle editor shots | Absolute paths only. Scene smoke first. |
| machine | Laptop and performance runs | A stall on one machine is "unknown" until rerun on the desktop. |
| tool | Framework tools | Suites and the selftest. No game. |
| feel | Motion only the operator can judge | A sliders job, then the operator. |

Builds (reworded day 26, the operator). The limit is on builds, not a queue of jobs. Batching (the Lead Operations document "Batching") keeps the builds minimal - at most two builds run at once and a proof-only job is not queued while the build it needs is still waiting to compile.

Enforcement: "[job queue tool] add --test-tag" (RUNNERFIX1) refuses a builder job without a tag, and "[brief header tool] --job" prints its path.
