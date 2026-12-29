# Changelog

All notable changes are listed here, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/) (rules in `ROADMAP.md`, "Versioning").
Entries for 1.0.0 and earlier were written on the day of the release; they are kept as written, with only the headings regrouped.

## [Unreleased]

### Added
- `blender/reference_match.py` measures an object in a photo and compares your Blender model with it from the same viewpoint. Example with a real photo: `docs/examples/phone-box/`.
- `python3 _tools/update.py plugins` gets the 10 Obsidian plugins and the theme from their official releases. Tested in Obsidian 1.15.1 on macOS.
- Codex steps for updating the plugin and for searching your own notes; `scripts/install.py --codex`; `AGENTS.md` for Codex.
- `scripts/test_portability.py`: runs the README's install, update and own-notes steps in the real Claude Code and Codex programs, without a login. It runs on Windows and Linux for every pull request.
- Eight coding notes with run code where it says so: types, buffers, Parallel Luau, behavior trees, floor plans, React-Lua and Fusion, the MicroProfiler, and automatic checks and publishing.
- Kit modules `Pack`, `Behavior` and `Rooms`; a Parallel Luau speed test; the same shop button in React-Lua and Fusion (`roblox-template/examples/ui/`).
- `roblox-template/scripts/publish_place.py`: uploads a place with Open Cloud. Tested against a local stand-in, not against Roblox.
- README: what to do when the plugin download takes longer than Claude Code's two minutes.
- A small FiveM resource with one safe server event and a test that runs without a server (`docs/examples/fivem-treat/`).
- The last nine game profiles are written, with sources and fresh numbers: Tower Defense Simulator, Forsaken, Dandy's World, Break and Steal an Egg, DONT SPLASH, Throw Food For Animals, 99 Nights in the Forest, Blade Ball and Jujutsu Shenanigans.
- FiveM guide to saving, loops and menus, with a money bug that a common query causes.
- Sixteen more public projects compared: licence, use and reason.
- The skills map says where to start when several skills do the same job, and lists the 55 `rbx-*` checkers.

### Fixed
- Seven notes called DONT SPLASH a runner. It is a co-op horror game about noise.
- The session-start hint did not work in Codex on Windows, which has no `cat`.
- Three skill descriptions were not valid YAML. Claude Code and Codex accepted them, stricter tools would not.
- The coding map showed ten written notes as empty stubs.
- The vault's setup page named skills that are not in the download.
- Skills and README no longer assume macOS or Claude Code.

## [1.1.0] - 2026-12-29

### Added
- Vault search can cover your own notes too: set `DEVOS_MY_NOTES` to your folder. README steps included.
- Coverage map of 81 Roblox feature areas, five guides for the gaps, and the thirteen empty coding and VFX notes written out, with their pure logic run by `scripts/check.sh`.
- `roblox-template/src/shared/Kit/`: 15 modules for boats, sea, towing, helicopters, dispatch, casualties, fire and more, with unit tests and Studio checks.
- Engine guides, rescue and FiveM notes, a Blender 5 changes note and a comparison of public packs.
- `scripts/check_updates.py`: shows what is new in the official Roblox docs.
- `scripts/install.py` and README steps for people who cannot use `/plugin`.
- Installed skills map and vault inventory.
- `blender/devos_asset.py` reports `warnings` per object. They do not block the export: a rig that would not be exported, neighbouring faces that point opposite ways, closed loose parts that point inward, faces without area, more than one UV map, missing image files, wrong colour space, more than 20,000 triangles, and glow colour without a texture. Ideas from HonzaVCX's import kit (see `CREDITS.md`); no code copied.
- Vault updater `vault/_tools/update.py` (ADR-22): `check`, `plan`, `apply`, `conflicts`, `resolve` and `rollback`. It keeps users' edits, personal files and Obsidian settings while taking official updates. `scripts/build_vault_release.sh` builds release zips from committed files; `vault/_tools/release.json` holds the vault version. Guide: `docs/workflows/UPDATING_YOUR_VAULT.md`. CI job `updater` runs its tests on Windows, macOS and Linux with Python 3.10 and 3.13.
- Skills `community-research`, `resource-inspection`, `knowledge-synthesis`, plus `docs/mission/RESEARCH_COVERAGE.md` and `docs/mission/KNOWLEDGE_EXTRACTION.md`.
- `ROADMAP.md`, `CONTRIBUTING.md`, `SECURITY.md`, issue and pull request templates, and `docs/SKILL_REGISTRY.md`.
- GitHub Actions workflow `.github/workflows/check.yml` (the `static` job passed on PR 1 and PR 2).
- `docs/mission/`: baseline audit of 2026-12-15 and a mission status file with resume steps.
- `docs/mission/CROSS_COMMUNITY_SYNTHESIS.md`: first cross-community synthesis (evidence-labelled findings, overlaps, proposals P1-P4, Discord terms check).
- `docs/workflows/STUDIO_MCP_CONNECTION_CHECKLIST.md` (P3; not yet run).
- ADR-21 (automated Discord research paused).
- ADR-18 to ADR-20 (single workspace, vault edited in repo, Discord research and download rules).

### Changed
- Vault search leaves out the two index files. On 16 test questions the right note is in the top three 12 times instead of 11, and a lookup reads about a third as many words as before this release.
- `scripts/check.sh` runs its steps at the same time.
- The secret scan now reads files with spaces or quotes in their names. It skipped most of the vault before.
- `CLAUDE.md` has a short work order for tasks that need several skills.
- `scripts/sync_vault.sh` now requires the source vault path. It used to default to an old path and run `rsync --delete` over `vault/`, which would erase edits made in this repo. Breaking for anyone who ran it without an argument: pass the path explicitly.
- `vault/` is now edited in this repository (ADR-19); `CLAUDE.md`, `README.md` and `docs/README.md` say so.
- Reference workflow: record which sides have a reference; render a Blender model from the reference camera before export (P1).
- ADR-09 status corrected to match the 2026-12-14 verified Studio MCP connection.

### Fixed
- `vault-research` no longer tells the agent to `cd` into the vault. Claude Code blocked that from a game folder.
- `blender/devos_asset.py` counts triangles and sizes after modifiers, as the exporters write them. A 12-triangle cube with a subdivision modifier used to pass and export 49,152 triangles. Assets that export with no triangles are now rejected.
- `blender/devos_asset.py` rejects scenes whose Unit Scale is not 1, and the FBX export no longer applies it. A 4-stud cube at Unit Scale 0.01 used to pass and export at 0.04 studs. Set Unit Scale to 1 in files that now fail.
- `blender/devos_asset.py` checks and exports only the collection named `EXPORT` when the file has one, as the pipeline doc already said. Reference objects used to ship too. Without that collection the whole scene still ships, and the new report field `scope` says which was used. Files with an `EXPORT` collection that rely on objects outside it need those moved in. An `EXPORT` collection that is empty or unticked is an error; it does not fall back to the whole scene.
- `blender/devos_asset.py` rejects curves and text that have faces ("convert to mesh"). The FBX used to leave them out without a word, and the GLB shipped them unchecked.
- `blender/devos_asset.py --format glb` exports the active scene only and leaves animation out, like the FBX. Every scene in the file used to ship, while the report covered one. Anyone who used the GLB for animation needs another route: neither format carries it now.
- `blender/devos_asset.py` finds unapplied rotation in every rotation mode, plus delta rotation and delta scale. It used to read only the Euler angles, so a rotated object that came from a GLB (quaternion mode) passed. Apply transforms (Ctrl+A) in files that now fail; that clears delta transforms too.
- `blender/devos_asset.py` rejects scale and rotation that an object gets from a parent or constraint. A model under a scaled Empty used to pass. Moving the parent is still fine, and objects held by a bone are checked on their own transform only.
- `blender/devos_asset.py` rejects objects that are switched off with the monitor icon, on the object or its collection. They used to ship at the origin and without their modifiers. Switch them on, or move them out of what is exported. The eye and camera icons still make no difference.
- `blender/devos_asset.py` leaves out unticked collections when there is no `EXPORT` collection. The GLB used to include them, and the report approved them for the FBX, which left them out.
- `blender/devos_asset.py` puts textures inside the FBX (Path Mode Copy, Embed Textures), as Roblox's export guide says. An FBX used to arrive grey when the image was not at its old path on the same computer. Files with textures get larger. Different images need different file names now; an FBX that would mix them up is refused.
- The README, the pipeline doc and register item W15 no longer say that unticking "Upload to Roblox" avoids uploads. A Studio test on 2026-12-24 showed that meshes and images are uploaded anyway.
- The export report stores the name of the `.blend` file, not its full path, so private folder names no longer reach a repository through the report.
- `blender/devos_asset.py` keeps folder paths out of the exported files. Every FBX held the full path of its `.blend` file and images. An FBX or GLB whose images or names still hold a home folder, a macOS disk or the path of a `.blend` file is refused, even with `--force`; Blender puts that path in every render. FBX files made earlier still hold the paths: export them again before sharing.
- `blender/devos_asset.py` writes one report per format, `<asset>.fbx.json` and `<asset>.glb.json`. Both formats used `<asset>.json`, so the second export overwrote the first report. Reports with the old name are not updated any more; delete them after the next export.
- `blender/devos_asset.py` measures `dimensions_studs` on the mesh after modifiers. With Subdivision as the last modifier the report said 4 studs for a mesh exported at 3.36.

### Paused
- Automated Discord research (ADR-21): compliance of AI-controlled Discord browsing is unresolved. Existing findings kept; Phase 5 stays incomplete.

### Deferred
- P2 (UI standard): waits for contrast and spacing figures checked against official Roblox documentation.

### Not verified
- The FBX that the changed exporter writes has not been imported into Roblox Studio. It was checked in Blender only.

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
