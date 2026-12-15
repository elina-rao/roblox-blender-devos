# Revised Architectural Decisions

Also covers: SECOND_STAGE_ARCHITECTURE_REVIEW. Builds on `~/Documents/Roblox-Obsidian-Vault-2.5.0/ARCHITECTURE_AUDIT/11_ARCHITECTURAL_DECISIONS.md` (14 proposed ADRs, 2026-12-14). That audit stays where it is, outside the vault.

## Second-stage review: what changed since the audit

| Audit finding | Now |
|---|---|
| No Git repo, no code | Dev OS repo created in `~/Developer`, local commits. Game template with tested Luau |
| No Blender pipeline | Headless validator/exporter, 7 self-tests pass, FBX round trip keeps stud scale |
| Vault 99.7 % iCloud-only | Was fixed for the audit, **evicted again**: 2,504 files dataless on 2026-12-14. `brctl download` started; the durable fix still needs the user |
| 9 fragile `filhao-*` skills | Replaced by 5 task skills in the repo; originals left untouched in the vault |
| Windows-only paths | All new files use macOS paths |
| Git and Python missing (vault docs) | Present: Git 2.50.1, Python 3.15.2, Rokit with Rojo 7.7.1, StyLua 2.6.0, Selene 0.32.0, Wally 0.3.2, luau CLI, Blender 5.2.2 LTS |

## ADR status

| ADR | Decision | Status |
|---|---|---|
| 01 Vault = reference library, project work in game repos | Kept | **IMPLEMENTED** (skills read the vault; template has `docs/`) |
| 02 Roblox vault separate from personal vault | Kept | IMPLEMENTED (no merge done) |
| 03 Code in Git via Rojo, code-only mapping | Kept | **IMPLEMENTED + tested** (`rojo build` passes) |
| 04 Rokit pins toolchain | Kept | IMPLEMENTED (`roblox-template/rokit.toml`, versions = installed ones) |
| 05 Script-first Blender pipeline, manual Studio import | Kept | **IMPLEMENTED + tested** in Blender; Studio import NOT TESTED |
| 06 `.blend` outside Git | Kept | DOCUMENTED (`*.blend` ignored) |
| 07 Tiny core, task skills, hooks | Core + skills done. **Hooks deferred**: no enforcement need yet that `scripts/check.sh` doesn't cover; hooks change user settings | PARTIAL |
| 08 One knowledge path: `vault.py` | Kept | IMPLEMENTED (`vault-research`); search quality not measured |
| 09 Official Studio MCP only, test places only | Kept | IMPLEMENTED: connection verified 2026-12-14 once Studio was opened and signed in by hand (`MAC_DEVELOPMENT_ENVIRONMENT_REPORT.md`, `VERIFICATION_REPORT.md`). Connection checklist: `docs/workflows/STUDIO_MCP_CONNECTION_CHECKLIST.md` (not yet run as a checklist) |
| 10 Code outside iCloud; vault fully local | Kept, **raised to CRITICAL** | Repo in `~/Developer`. Vault still evicts |
| 11 Static checks + unit tests + recorded playtests | Kept. Test runner: plain `luau` CLI scripts (no framework needed yet) | IMPLEMENTED for pure modules |
| 12 Human approval matrix | Kept | In `CLAUDE.md` "Needs the user's approval" |
| 13 Vault under Git with upstream remote | **Changed: deferred.** Git inside an iCloud folder risks corruption, and the vault is not edited by the Dev OS anyway | DEFERRED |
| 14 Trim Obsidian plugins | Unchanged, user's call | DEFERRED |
| **15 (new)** Building standard: official 28 cm stud; touch sizes real, space sizes +25–50 % | New | DOCUMENTED, walk test pending |
| **16 (new)** Markdown task tracking, not GitHub Issues | New: one user, no collaborators, Issues would add a second system | DECIDED (see git policy) |
| **17 (new)** One Dev OS repo, new rather than reused | No existing repo on the authenticated GitHub account relates to this; upstream `Filhao2019/Roblox-Obsidian-Vault` is someone else's | DECIDED |
| **18 (2026-12-15)** This repo is the single workspace for the Dev OS mission | `~/Documents/Roblox-DevOS-Vault` is an unzipped copy of the 1.0.0 vault zip with no Git; working there would split the project. User chose the repo. The Documents copy is left untouched | DECIDED (user) |
| **19 (2026-12-15)** `vault/` is now edited in this repo | Follows from 18. `scripts/sync_vault.sh` no longer has a default source, so a run cannot silently overwrite repo edits from an old path | DECIDED |
| **20 (2026-12-15)** Discord: full read-only pass; downloads asked in batches | User choice. Findings stay in `local/` (gitignored); public docs get only paraphrased, unattributed patterns. Every download is listed as DISCOVERED and approved by the user per batch (name, source, size) | DECIDED (user) |
| **21 (2026-12-15)** Automated Discord research is paused | The Discord terms check (`docs/mission/CROSS_COMMUNITY_SYNTHESIS.md` section 8) left the compliance of AI-controlled Discord browsing unresolved: not clearly prohibited, not clearly approved. User choice: stop all automated Discord interaction, through Vesktop or the official client; no switch of client as a workaround. Existing research and source references are kept unchanged. Phase 5 stays incomplete. Other sources and unrelated mission work continue. Resumes only on the user's new authorization. Narrows ADR-20. Enforcement checked 2026-12-15: consistent across the repo and the installed plugin, by instruction only (`docs/reports/VERIFICATION_REPORT.md`) | DECIDED (user) |
| **22 (2026-12-15)** Vault updates use a three-way file merge, `vault/_tools/update.py` | Users customise their vault, so a release must not overwrite it. Each file is compared in three versions: the installed release (kept as its zip in `.devos/releases/`), the user's vault and the new release. Untouched files take the update, user-only edits stay, text edits on both sides merge line by line (Obsidian `.json` settings key by key), overlaps become conflicts the user resolves, personal files are never touched, every apply is backed up and can be rolled back. Chosen over git, because zip users have no history and most Obsidian users do not use git; clones still update with `git pull`. Standard library only, no new dependency. Release zips are built from committed files with `scripts/build_vault_release.sh`. Reviewed and hardened 2026-12-15: nothing is written through links, case-only and Unicode name differences are safe, an interrupted update is detected and rolled back, rollback protects edits made after the update, checksums are required. CI runs its tests on Windows, macOS and Linux. Tested on copies of a real 1.0.0 vault; no live release has used it yet (`docs/workflows/UPDATING_YOUR_VAULT.md`) | DECIDED |

## Open decisions (need the user)

1. **GitHub:** done. `elina-rao/roblox-blender-devos` created and pushed 2026-12-14.
2. **Public?** Done: the repo is public with release v1.0.0 (checked with `gh repo view` 2026-12-15). Pushes still need the user's approval.
3. **iPhone/iPad vault access.** If not needed, move the vault out of iCloud Documents (e.g. to `~/Developer/vaults/`) and the eviction problem disappears. If needed, set the folder to "Keep Downloaded" in Finder.
4. **Windows PC.** Kept separate. If it should build games too, clone the game repo there and run `rokit install`; no remote access is set up.
5. **LihFolk plugin.** Not installed; the new skills do not need it. Install only after its own review.
6. **First real game.** Needed to run the end-to-end test (blockout → asset → code → playtest).
