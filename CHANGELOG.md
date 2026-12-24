# Changelog

All notable changes are listed here, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/) (rules in `ROADMAP.md`, "Versioning").
Entries for 1.0.0 and earlier were written on the day of the release; they are kept as written, with only the headings regrouped.

## [Unreleased]

### Fixed
- `blender/devos_asset.py` counts triangles and sizes after modifiers, as the exporters write them. A 12-triangle cube with a subdivision modifier used to pass and export 49,152 triangles. Assets that export with no triangles are now rejected.
- `blender/devos_asset.py` rejects scenes whose Unit Scale is not 1, and the FBX export no longer applies it. A 4-stud cube at Unit Scale 0.01 used to pass and export at 0.04 studs. Set Unit Scale to 1 in files that now fail.

### Changed
- `CLAUDE.md` has a short work order for tasks that need several skills.
- `scripts/sync_vault.sh` now requires the source vault path. It used to default to an old path and run `rsync --delete` over `vault/`, which would erase edits made in this repo. Breaking for anyone who ran it without an argument: pass the path explicitly.
- `vault/` is now edited in this repository (ADR-19); `CLAUDE.md`, `README.md` and `docs/README.md` say so.
- Reference workflow: record which sides have a reference; render a Blender model from the reference camera before export (P1).
- ADR-09 status corrected to match the 2026-12-14 verified Studio MCP connection.

### Added
- Vault updater `vault/_tools/update.py` (ADR-22): `check`, `plan`, `apply`, `conflicts`, `resolve` and `rollback`. It keeps users' edits, personal files and Obsidian settings while taking official updates. `scripts/build_vault_release.sh` builds release zips from committed files; `vault/_tools/release.json` holds the vault version. Guide: `docs/workflows/UPDATING_YOUR_VAULT.md`. CI job `updater` runs its tests on Windows, macOS and Linux with Python 3.10 and 3.13.
- Skills `community-research`, `resource-inspection`, `knowledge-synthesis`, plus `docs/mission/RESEARCH_COVERAGE.md` and `docs/mission/KNOWLEDGE_EXTRACTION.md`.
- `ROADMAP.md`, `CONTRIBUTING.md`, `SECURITY.md`, issue and pull request templates, and `docs/SKILL_REGISTRY.md`.
- GitHub Actions workflow `.github/workflows/check.yml` (the `static` job passed on PR 1 and PR 2).
- `docs/mission/`: baseline audit of 2026-12-15 and a mission status file with resume steps.
- `docs/mission/CROSS_COMMUNITY_SYNTHESIS.md`: first cross-community synthesis (evidence-labelled findings, overlaps, proposals P1-P4, Discord terms check).
- `docs/workflows/STUDIO_MCP_CONNECTION_CHECKLIST.md` (P3; not yet run).
- ADR-21 (automated Discord research paused).
- ADR-18 to ADR-20 (single workspace, vault edited in repo, Discord research and download rules).

### Paused
- Automated Discord research (ADR-21): compliance of AI-controlled Discord browsing is unresolved. Existing findings kept; Phase 5 stays incomplete.

### Deferred
- P2 (UI standard): waits for contrast and spacing figures checked against official Roblox documentation.

## [1.0.0] - 2026-12-14

First public release. Install with `/plugin marketplace add elina-rao/roblox-blender-devos`, then `/plugin install roblox-devos@roblox-blender-devos`.

### Plugin
- Works in Codex as is (Codex reads `.claude-plugin/`); tested install from GitHub with codex-cli 0.162.1.
- Claude Code marketplace: `roblox-devos` (five Dev OS skills, standards, template, vault) and 11 vault topic plugins.
- SessionStart hook: tells Claude to use the Dev OS skills for any Roblox or Blender task.
- `building-design`, `blender-roblox` and `luau-engineering` now search the vault first, like `roleplay-systems`.
- `roblox-devos` now has a version (1.0.0). Installed copies update only when this number goes up.

First version of the Dev OS, built on the architecture audit of the same day.

### Packaged for sharing 2026-12-14
- `vault/` bundled (Filhao2019 MIT + LihFolk V2 CC BY 4.0 + Dev OS folders); `README.md`, `CREDITS.md`, `LICENSE` (MIT for original work).
- Agent paths now point at `vault/`; `scripts/sync_vault.sh` refreshes it.

### Verified 2026-12-14 (later the same day)
- Studio 3D import of the exported test cube: 4.000 × 4.000 × 4.000 studs.
- Job remote in Play mode (1 client): bad ids ignored, cooldown holds.
- Avatar measured at 5.60 studs; static camera check of corridor, door, ceiling.
- Vault set to Keep Downloaded; search and unit tests run.
- Discord read-only research: `docs/research/DISCORD_COMMUNITY_RESEARCH.md`.

### Added
- `CLAUDE.md` core (~40 lines) with task sizing, rules and approval list.
- Skills: `roleplay-systems`, `building-design`, `luau-engineering`, `blender-roblox`, `vault-research` (replace the vault's 9 `filhao-*` skills for work on this Mac).
- Building and interior standard (official 28 cm stud, touch vs space sizes, dimension table, 11 room programs, kit rules, budgets).
- Architectural planning and reference-to-Roblox workflows.
- Blender → Roblox pipeline doc and `blender/devos_asset.py` validator/exporter with 7 self-tests.
- `roblox-template/`: Rokit-pinned Rojo project, `Guard` validation module, example secure remote, 16 Luau tests.
- Roleplay research: role loops, economy numbers, authority table, build order.
- Architecture, source-of-truth, git policy, resource inventory, environment, weakness and verification reports.
- `scripts/check.sh` running every check.

[Unreleased]: https://github.com/elina-rao/roblox-blender-devos/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/elina-rao/roblox-blender-devos/releases/tag/v1.0.0
