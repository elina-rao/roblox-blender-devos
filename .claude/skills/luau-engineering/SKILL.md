---
name: luau-engineering
description: Write, review or structure Roblox Luau code: Rojo project layout, modules, client/server split, secure RemoteEvents, DataStores, performance, testing and linting. Use for any Luau script, "set up a Rojo project", "review this script", "is this remote secure", "optimise", or a new game repo.
---
Paths below are relative to the Dev OS root: `${CLAUDE_PLUGIN_ROOT}` when this skill comes from the plugin, otherwise this repo's root.

# Luau engineering

First, search the vault for the topic with the `vault-research` steps (2–4 Roblox terms, e.g. "session lock datastore", "remote security") and read the best matching section. Skip only for a one-line fact you already have from the docs below. Cite the notes you use.

New game repo:
1. Copy `roblox-template/` to `~/Developer/<game>` (not iCloud). `git init`, then `rokit install`.
2. Code-only Rojo mapping: `src/shared` → ReplicatedStorage.Shared, `src/server` → ServerScriptService.Server, `src/client` → StarterPlayerScripts.Client. Maps, models and UI stay in the place file.
3. `rojo serve` + the Rojo Studio plugin to sync into a **test place**.

Every change:
- `--!strict`, one responsibility per module, `task.*` instead of `wait/spawn`.
- Remotes: client sends intent; server validates with `Shared.Guard` (type, allowlist, range, rate) plus distance and permission. Pattern: `src/server/Jobs.server.luau`.
- Data: session-locked profile, save on change/leave/BindToClose. Never DataStore writes from tests against a live place.
- Pure logic goes in modules without Roblox APIs and gets a test in `tests/*.spec.luau` (run with `luau`).
- Before done: `luau tests/<file>.spec.luau`, `stylua --check src tests`, `selene src`, `rojo build -o /tmp/check.rbxl`.

Reviewing a remote ("can this be exploited?"): list every `OnServerEvent` / `OnServerInvoke`, then for each one check, in order:
1. Every argument is checked with `Shared.Guard` (type, finite number, range, string length, allowlist) before use; a table argument is checked field by field.
2. The player is allowed to do it now: permission, distance to the target, cooldown via `Guard.newRateLimiter`.
3. The server computes results (price, damage, reward); a value the client sends is intent only, never an outcome.
4. A rejected call returns or logs quietly; it never errors, and never trusts the client to retry correctly.
5. A `RemoteFunction` client callback is never invoked from the server (a hostile client can stall it).
Report one line per remote: `name | verdict | missing checks | file:line`. Rank findings by severity. Label the result `reviewed`, not `tested`, unless you ran an exploit-style call against it.

Before planning a Roblox API you are unsure of, ask the Roblox Studio MCP `get_best_practices` or Context7 (`/roblox/creator-docs`); Roblox changes faster than training data.
Movement, UI, audio and VFX pitfalls (one line each): `~/.claude/skills/4ghouls-prompter/references/pitfalls/roblox.md` (global skill, not copied here).
Deeper checklists: vault `15 Engineering Practice/` (Security Review, Performance Audit, QA). Review output: findings ranked by severity with file:line.
