---
name: luau-engineering
description: 'Write, review or structure Roblox Luau code: Rojo project layout, modules, client/server split, secure RemoteEvents, DataStores, performance, testing and linting. Use for any Luau script, "set up a Rojo project", "review this script", "is this remote secure", "optimise", or a new game repo.'
---
Paths below are relative to the Dev OS root. In the Claude Code plugin that is `${CLAUDE_PLUGIN_ROOT}`. Otherwise it is the folder that contains the `.claude/skills/` folder this file is in.

# Luau engineering

First, search the vault for the topic with the `vault-research` steps (2–4 Roblox terms, e.g. "session lock datastore", "remote security") and read the best matching section. Skip only for a one-line fact you already have from the docs below. Cite the notes you use.

New game repo:
1. Copy `roblox-template/` to `~/Developer/<game>` or another folder that no cloud service syncs. `git init`, then `rokit install`.
2. Code-only Rojo mapping: `src/shared` → ReplicatedStorage.Shared, `src/server` → ServerScriptService.Server, `src/client` → StarterPlayerScripts.Client. Maps, models and UI stay in the place file.
3. `rojo serve` + the Rojo Studio plugin to sync into a **test place**.

Every change:
- `--!strict`, one responsibility per module, `task.*` instead of `wait/spawn`.
- Remotes: client sends intent; server validates with `Shared.Guard` (type, allowlist, range, rate) plus distance and permission. Pattern: `src/server/Jobs.server.luau`.
- Data: session-locked profile, save on change/leave/BindToClose. Never DataStore writes from tests against a live place.
- Pure logic goes in modules without Roblox APIs and gets a test in `tests/*.spec.luau` (run with `luau`).
- Before done: `luau tests/<file>.spec.luau`, `stylua --check src tests`, `selene src`, `rojo build -o <temp folder>/check.rbxl`.

Before planning a Roblox API you are unsure of, ask the Roblox Studio MCP `get_best_practices` or Context7 (`/roblox/creator-docs`); Roblox changes faster than training data.
If the separate `4ghouls-prompter` skill is installed, its `references/pitfalls/roblox.md` lists movement, UI, audio and VFX pitfalls in one line each (not part of the Dev OS).
Deeper checklists: vault `15 Engineering Practice/` (Security Review, Performance Audit, QA). Review output: findings ranked by severity with file:line.
