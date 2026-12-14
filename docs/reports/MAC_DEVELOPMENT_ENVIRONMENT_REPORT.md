# Mac Development Environment Report

Date: 2026-12-14. Also covers: DISCORD_RESEARCH_REPORT, GITHUB_REPOSITORY_AUDIT, RESEARCH_PROGRESS.

## 1. Toolchain (VERIFIED by running `--version`)

| Tool | Version | Path |
|---|---|---|
| macOS | Darwin 25.5.0, Apple Silicon | — |
| Git | 2.50.1 (Apple) | `/usr/bin/git` |
| Python | 3.15.2 | python.org framework |
| GitHub CLI | logged in as `elina-rao`, scopes repo/workflow/gist/read:org | `/opt/homebrew/bin/gh` |
| Rokit, Rojo 7.7.1, StyLua 2.6.0, Selene 0.32.0, Wally 0.3.2 | — | `~/.rokit/bin` (global `rokit.toml` is empty) |
| luau CLI | present | `/opt/homebrew/bin/luau` |
| luau-lsp, lune | **not installed** | — |
| Blender | 5.2.2 LTS | `/Applications/Blender.app` (not on PATH) |
| Roblox Studio | installed; `StudioMCP` helper runs | `/Applications/RobloxStudio.app` |
| Obsidian, Vesktop, Discord, Chrome, Safari | installed; Obsidian and Vesktop running | — |

## 2. GUI and automation capabilities

| Mechanism | Result | Status |
|---|---|---|
| Computer-use, background mode (`app_*` tools) | Access granted for Vesktop and Roblox Studio. Vesktop window captured. Clicking refused: Vesktop is on another desktop Space and the user's current Space is a full-screen app, so it cannot be brought over | VERIFIED. Navigation worked once full-screen control was granted (2026-12-14) |
| Accessibility tree in Vesktop | Empty (Electron app exposes no AX elements) | VERIFIED. Navigation must use coordinates |
| Roblox Studio MCP | Tools available; `list_roblox_studios` returned none. `open -a RobloxStudio` did not leave a running Studio (only `StudioMCP` processes) | VERIFIED 2026-12-14: Studio signed in, `open_place`, `execute_luau`, Play mode, `screen_capture` all work |
| Built-in browser and Claude in Chrome | Available | Not needed this run |
| Blender headless (`-b --python`) | Works; used for the pipeline tests | VERIFIED |
| Terminal / shell | Full | VERIFIED |

macOS App Management blocks Blender's Python from writing `.pyc` into `Blender.app`. Fix used everywhere: `--python-expr "import sys; sys.dont_write_bytecode = True"` (from the earlier LihFolk-Schnell mission, re-confirmed: no prompt appeared this run).

## 3. Windows gaming PC

No remote connection found or configured. It stays separate. If it should build games later: install Git + Rokit, clone the game repo, `rokit install`. Paths in the new docs are macOS-only.

## 4. Discord (Vesktop) research

Done 2026-12-14 with full-screen control, read-only. Findings: `docs/research/DISCORD_COMMUNITY_RESEARCH.md`. No messages sent, no servers joined, nothing downloaded.

## 5. GitHub audit (read-only)

| Check | Result |
|---|---|
| Authenticated account | `elina-rao` (confirmed by the user's approval to push) |
| Upstream vault `Filhao2019/Roblox-Obsidian-Vault` | public, latest release `v2.5.0`, pushed 2026-12-08 (commits after the release) |
| Local `.git` in the project folder or vault | none |
| New repo `~/Developer/roblox-blender-devos` | created, local commits only, no remote |
| Vault's own CI workflow (`.github/workflows/vault-checks.yml`) | present, cannot run (no Git remote) |

Status: **PUSHED TO REMOTE** as `elina-rao/roblox-blender-devos` (user approved, 2026-12-14).

## 6. External research progress

| Source | Used for | Evidence |
|---|---|---|
| Roblox Creator docs via Context7 (`/roblox/creator-docs`): `art/blender.md` | FBX/glTF export and import settings | DOCUMENTED CLAIM; FBX scale DEMONSTRATED in Blender |
| `physics/units.md` | 1 stud = 28 cm | VERIFIED FACT (official doc) |
| `studio/avatar-settings.md` | avatar heights 5 vs 6–6.5 studs | DOCUMENTED CLAIM |
| `resources/beyond-the-dark/building-architecture.md` | grid, packages, units imported as studs | DOCUMENTED CLAIM |
| Vault `12 Roleplay Systems/`, `13 Environment Building/`, `15 Engineering Practice/` | RP and building baselines | notes are `status: untested` |
| Community/Discord sources | `docs/research/DISCORD_COMMUNITY_RESEARCH.md` | CREATOR CLAIM |
| Rojo/Rokit upstream docs | Not re-checked; template uses currently installed, working versions | DEMONSTRATED locally |
