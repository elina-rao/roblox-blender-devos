---
title: Automatic Checks and Publishing
date: 2026-12-29
tags: [coding, tools, release]
status: untested
---

# Automatic Checks and Publishing

Let a computer run the checks on every change, and upload the place with one command.

In this repository, style, lint and build run on GitHub's Windows computers for every pull request. The logic and type checks run on a Mac with `scripts/check.sh`, not on GitHub yet. The upload script was tested on 2026-12-29 against a stand-in for Roblox on our own computer. **It has not uploaded to Roblox yet.**

## Checks on every change
| Check | Command | Finds |
|---|---|---|
| Logic | `luau tests/Kit.spec.luau` | Wrong results |
| Types | `luau-lsp analyze` | Wrong or missing values |
| Style and mistakes | `stylua --check src tests`, `selene src` | Unused and undefined names |
| Build | `rojo build -o game.rbxl` | A broken project file |

Pure logic without Roblox services can be tested this way. Everything else needs Studio, see [[Device and Multiplayer Test Plan]].

A GitHub workflow that works: `.github/workflows/check.yml`, job `template`. Tool versions are pinned in `roblox-template/rokit.toml`.

## Upload the place
```bash
rojo build -o game.rbxl
python3 scripts/publish_place.py <place id> game.rbxl
```

This saves a version. Players see nothing. Add `--publish` to make it live.

1. Make the API key in the Creator Dashboard under **your user**, not a group: group keys cannot get the publish permission.
2. Give it one game and one permission: `universe-places:write` to save, `universe:publish` to publish.
3. Put it in the environment as `ROBLOX_API_KEY`. In GitHub: a repository secret, used only by a job a person has to approve.

## Common mistakes
- Publishing on every push. Save automatically, publish by hand after a playtest. See [[Release and Rollback Runbook]].
- A place that was partly built in Studio. The upload replaces the whole place, so whatever is not in the file is gone from the new version. Move it into Rojo first: [[Script Sync and Rojo Syncback]].
- Places with `EditableImage`, `EditableMesh`, `PartOperation`, `SurfaceAppearance` or `BaseWrap`: the API does not update those. Publish them from Studio.
- Believing the first answer. Roblox works on the file afterwards. The script asks until it is done and fails when Roblox refuses it.

## References
- [Place publishing with Open Cloud](https://create.roblox.com/docs/en-us/cloud/guides/usage-place-publishing.md) — official docs · opened 2026-12-29

See also: [[Open Cloud Apps and Webhooks]] · [[External Tooling - Rojo Wally Selene StyLua]] · [[Release and Rollback Runbook]]

Links: [[Coding MOC]] · [[00 Home]]
