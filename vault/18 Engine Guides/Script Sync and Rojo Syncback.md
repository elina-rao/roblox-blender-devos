---
title: Script Sync and Rojo Syncback
date: 2026-12-28
tags: [engine, tools, scripting]
status: researched
---

# Script Sync and Rojo Syncback

Two ways to get Studio code onto disk: Script Sync (built into Studio, scripts only, two-way) and Rojo syncback (a one-time import of a saved place into a Rojo project).

## When to use it
- **Script Sync**: you build in Studio with Team Create and want scripts in Git and in your own editor. No tools to install.
- **Rojo**: the files are the source of truth, models included.
- **Syncback**: once, when moving an existing place to Rojo, or to bring back a building pass done in Studio.

## Script Sync, step by step
1. Select folders in Explorer, right-click, **Script Sync → Sync with Directory…**, pick a folder inside your Git repository.
2. Edit the `.luau` files. `name.server.luau` is a server script, `name.client.luau` a client script, `name.luau` a module.
3. To remove a synced root: **Stop Sync** first, then delete.

## Syncback, step by step
Run it on a clean branch you can throw away. It can delete and rewrite files.

```bash
rojo syncback syncback.project.json --input level.rbxl --dry-run --list
rojo syncback syncback.project.json --input level.rbxl
git add -A && git diff --cached --stat
```

Read the whole dry-run list first. Then rebuild with `rojo build`, open the result and test it.

## Common mistakes
- Syncing a folder that also holds parts: only scripts and folders sync.
- Syncing scripts that have attributes or tags. Script Sync ignores them, which can lose data.
- Two people editing the same synced script.
- Expecting a Git merge to update the shared place. It does not.

## How to test
Change one line on disk and see it in Studio, then the other way. For syncback, a second dry run after rebuilding should list nothing. **Not tested here.**

## References
- [Script Sync](https://create.roblox.com/docs/en-us/scripting/sync.md) — official docs · opened 2026-12-28
- [Rojo Syncback](https://create.roblox.com/docs/en-us/projects/rojo/syncback.md) — official docs · opened 2026-12-28

Written from the official Roblox Creator Docs (CC BY 4.0), reworded and shortened.

See also: [[Version Control Workflow]] · [[Project Architecture and Frameworks]] · [[External Tooling - Rojo Wally Selene StyLua]]

Links: [[Engine Guides MOC]] · [[00 Home]]
