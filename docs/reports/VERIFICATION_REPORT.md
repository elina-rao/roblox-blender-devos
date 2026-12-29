# Verification Report

Date: 2026-12-14. Also covers: INTEGRATION_PLAN (the order below), INTEGRATION_CHANGELOG (`CHANGELOG.md`).
Labels: IMPLEMENTED, VERIFIED, DOCUMENTED, NOT TESTED, BLOCKED, DEFERRED, PENDING AUTHORIZATION.

## What ran and passed

| Check | Command | Result | Label |
|---|---|---|---|
| Luau unit tests (Guard: types, NaN, inf, allowlist, rate limiter) | `luau tests/Guard.spec.luau` | 16/16 pass | VERIFIED |
| Format | `stylua --check src tests` | clean | VERIFIED |
| Lint | `selene src` | 0 errors, 0 warnings | VERIFIED |
| Rojo build of the template | `rojo build` | builds a 2.9 KB place | VERIFIED |
| Blender validator: good asset passes; bad name, unapplied scale, 5 materials, triangle budget rejected | Blender 5.2.2 headless | 5/5 | VERIFIED |
| FBX export + sidecar; re-import keeps a 4-stud cube at 4.0 × 4.0 × 4.0 | same | 2/2 | VERIFIED |
| Doc and skill paths resolve | `check.sh` step | pass after fixes (it caught 3 broken paths during the build) | VERIFIED |
| Secret scan over repo files | `check.sh` step | no hits | VERIFIED |
| Skill files well formed (name matches folder, description present) | frontmatter parse | 5/5 | VERIFIED |
| Core context size | `CLAUDE.md` | ~605 tokens; skills 300–460 tokens each, loaded on demand | VERIFIED |
| 4ghouls zip vs installed skill | byte compare | 6/6 identical | VERIFIED |
| Vesktop capture through computer-use | `app_screenshot` | works | VERIFIED |
| Upstream vault release status | `gh repo view` | v2.5.0 latest, newer commits on main | VERIFIED |
| Rojo-built template opened in Studio; Guard module runs in the engine | Studio MCP `open_place` + `execute_luau` | ModuleScript/Script/LocalScript in place; Guard correct | VERIFIED |
| Job remote in Play mode | Studio MCP, client fires remote | invalid ids ignored; "Police" accepted; spam in 5 s cooldown blocked; "EMS" accepted after | VERIFIED (1 client) |
| Studio 3D import of exported FBX | Studio 3D Importer, no upload | 4.000 × 4.000 × 4.000 studs, rotation 0 | VERIFIED 2026-12-14, for the exporter of that date |
| Studio 3D import of an FBX from the exporter as changed on 2026-12-25 (textures inside, folder paths cut) | Not run: imports add permanent assets to the account | — | **NOT COMPLETED** |
| 2-player test (Server & Clients, 2 players) | Studio MCP on server + both clients | Player1 Police, Player2 EMS at once (per-player cooldown); spam in own cooldown blocked; each sees the other's job; client-side `SetAttribute` spoof did not reach the server | VERIFIED |
| Walk test with a moving character | `character_navigation` | walked 8-wide corridor, 4 × 8 door, 10-step stair (0.7 × 1, no-collision steps + invisible ramp) to a 7-stud landing; ended Running on `Landing` | VERIFIED |
| Avatar height | measured in Play | 5.60 studs (R15) | VERIFIED |
| Vault iCloud state | Finder Keep Downloaded + `brctl download` | 0 dataless files, folder pinned | VERIFIED |
| Vault search and unit tests | `vault.py search`, `unittest` | search returns ranked notes; 7/7 tests pass | VERIFIED |
| Vault `check` | `vault.py check` after fix | 0 errors, 1,566 notes, 30 media verified; 8/8 unit tests | VERIFIED |
| Community read-only pass | computer use | 4 communities read, nothing sent or downloaded | VERIFIED |

Full run: `scripts/check.sh` → see the final line printed by the last run in the session (ALL CHECKS PASSED).

## Not tested, blocked or pending

| Item | Why | Label | Unblock |
|---|---|---|---|
| Rojo live sync (`rojo serve` + Studio plugin) | Rojo 7.7.1 plugin, HTTP allowed for `localhost:34872` only, Script Injection allowed (user approved 2026-12-14) | probe file created, edited and deleted on disk; each change showed up in Studio within ~3 s | VERIFIED |
| Reference-image workflow on a real building | no reference supplied | NOT TESTED | give Claude photos of one building |
| GitHub remote, push | done 2026-12-14 after approval | VERIFIED (private, HEAD matches origin/main) | — |
| Hooks, luau-lsp, validator pivot/normal checks | deliberately left out | DEFERRED | register W6, W8, W11 |

## Integration order used

1. Baseline: read the audit (01, 11, 12), listed vault, tools, downloads.
2. Built and tested the Blender pipeline first (largest gap, fully testable here).
3. Built and tested the Roblox template.
4. Wrote the standards, workflows and research the skills point to.
5. Wrote 5 skills and the core file; linked 4ghouls.
6. Audited resources, GitHub and GUI access.
7. Wrote `scripts/check.sh`; ran it until every path and test passed.

## ADR-21 enforcement check (2026-12-15)

Question: can any skill, hook, command, agent or scheduled job start Discord research through Vesktop or the official Discord client?

| Place checked | Method | Result | Label |
|---|---|---|---|
| Installed `roblox-devos` plugin (`installPath` `~/.claude/plugins/cache/roblox-blender-devos/roblox-devos/1.0.0`, commit 6e08c0f) | `installed_plugins.json`; listed `.claude/skills` | 5 skills only. **No `community-research` skill**: version 1.0.0 predates it (added in 25dbedb). Nothing to update, and no copy was made | VERIFIED |
| Two older cache folders and the marketplace clone (also at 6e08c0f) | listed skills; grep for "discord" and "vesktop" outside `vault/` | Same 5 skills. Matches are in docs and reports only (research findings, the environment report), not in skills or hooks | VERIFIED |
| Plugin and repo hooks | read `hooks/hooks.json` | One SessionStart hook that prints `hooks/session-start.md`; no Discord text | VERIFIED |
| Repo `.claude/`, `hooks/`, `.github/workflows/`, `scripts/`, `blender/`, `roblox-template/` | grep | Only `.claude/skills/community-research/SKILL.md`, which carries the ADR-21 pause notice | VERIFIED |
| Vault topic plugins (`vault/.plugins`, repo and installed) and the `~/Documents/Roblox-DevOS-Vault/.claude` folder | grep in `SKILL.md` files | No Discord matches | VERIFIED |
| User-level skills, commands, agents, hooks, settings | grep `~/.claude/` | No Discord research trigger. Matches are unrelated: an image-edit skill (Discord banners), a video skill's planned webhook, a prompt skill that lists public Discord write-ups as a source type | VERIFIED |
| Scheduled jobs | app scheduled tasks, session cron, cloud routines (`RemoteTrigger list`), user crontab, `~/Library/LaunchAgents` | None of them exist, except one LaunchAgent for usage resets, which has no Discord text | VERIFIED |

Result: ADR-21 is consistent across the repository and the installed plugin. No automated path starts Discord research.

Limits, still open:
- Enforcement is by instruction (ADR-21, the skill notice, `MISSION_STATUS.md`), not by a technical block. Computer use still needs the user to grant each app (`request_access`). No hook denies it (ADR-07 defers hooks).
- `main` already holds `community-research` without the pause notice; the notice arrives only when PR 4 is merged. Updating the plugin from `main` before that would install the skill without it. Do not update the plugin until PR 4 is merged. Version 1.0.0 is unchanged, so no automatic update is expected; this was not tested.
- Cloud routines were listed with this account only. Sessions in other apps or on other machines were not checked.

## Vault updater review (2026-12-15)

Review of `vault/_tools/update.py` before merge. "Verified" means a test or run on this Mac showed it; CI results are in the `updater` job of PR 5.

| Area | Verified | How |
|---|---|---|
| Zip paths leaving the vault, absolute paths, Windows drive and reserved names, names differing only in case, damaged zips | Refused | Unit tests |
| A zip entry marked as a symlink | Written as a plain file | Unit test |
| A symlinked folder inside the vault | Never written through | Unit test; fails when the guard is removed |
| Checksums | Required; mismatch and missing checksum refused; real 102 MB download verified | Unit tests; live GitHub run |
| Case-only rename on a case-insensitive disk | File kept (the first version deleted it) | Unit test on APFS; fails with the old code |
| New official file vs personal file in other letter case or Unicode form | Personal file kept | Unit tests |
| Windows line endings and byte-order marks | Not counted as edits; kept in merges | Unit tests |
| Notes moved in Obsidian | Updated in their new place | Unit test |
| Bootstrap of a 1.0.0 vault | Detects 1.0.0, downloads it from GitHub, starting point 2980 of 2980 files unchanged | Copy of a real vault |
| Wrong starting point | Refused when fewer than half the files match | Unit test |
| Interrupted update | `kill -9` after 867 of 2,852 files: marker kept, `plan` refused, `rollback` restored the vault byte for byte | Copy of a real vault |
| Failed rollback, full disk, read-only files | Rollback can be rerun; nothing changed before a refusal | Unit tests |
| Rollback after later edits | Stops; `--force` saves the edits first | Unit test |

Not verified here: a run on a real Windows machine (CI only), a real release after 1.0.0, iCloud or OneDrive placeholder files, and Obsidian running during an update (the guide says to close it).

## Release 1.1.0 (2026-12-29)

Release: https://github.com/elina-rao/roblox-blender-devos/releases/tag/v1.1.0, tag on merge commit `ddb8ffb`. Its files are identical to the tested commit `4947a4d`.

| File | Size | SHA-256 |
|---|---|---|
| `Roblox-DevOS-Vault-1.1.0.zip` | 102,112,964 bytes | `626424f1277cfd456e0f6ad5b6236690120700ab3150d302cd7c5b3a347678a7` |
| `update.py` | 40,728 bytes | `78a84c5eaabdc5af3dcccdc58b4969b34fc1b660241576d1ad135b0b995f34ff` |

**Before publishing**

| Check | Result |
|---|---|
| CI, all 7 required jobs (static checks; updater on Linux, Windows and macOS with Python 3.10 and 3.13) | Pass: [run 52512184737, attempt 4](https://github.com/elina-rao/roblox-blender-devos/actions/runs/52512184737). Earlier attempts had no macOS machine available |
| Update an edited 1.0.0 vault | 27 of the user's files untouched, 14 merged, 9 conflicts kept as the user's version, **0 lost**; rollback leaves 0 differences |
| Update a copy of a real, heavily edited vault | 24,389 untouched, 2 merged, 3 conflicts, **0 lost**; rollback leaves 0 differences |
| Does the update add errors to `vault.py check`? | 0 new errors in both. The errors the check reports there were in the test vaults already |
| Update a clean 1.0.0 vault | 3,023 files, 0 differ from a fresh 1.1.0 |

**After publishing, with the public files**

| Check | Result |
|---|---|
| 1.0.0 vault with the public `update.py` | Updated to 1.1.0; an edit was merged, an own note kept |
| Codex, fresh install in an empty profile | Gets 1.1.0 |
| Claude Code, plugin 1.0.0 in an empty profile, then the two README commands | Updated to 1.1.0. The download needed close to Claude Code's two-minute limit |

**Not tested:** auto-update arriving by itself, OneDrive or iCloud placeholder files, an update while Obsidian is open.

## Search and token use (2026-12-29, branch after 1.1.0)

`python3 -I scripts/vault_search_eval.py`: the right note is first in 16 of 30 questions and in the first three in 23 of 30. Fourteen of the questions were written before their first run. Ignoring filler words gained one question and joining singular with plural made the result worse, so the search was not changed.

| What an agent reads | Tokens (characters / 4) |
|---|---|
| One search answer, three notes | about 700 on average, 1,215 at most |
| One section of the best note | about 270 |
| The whole best note | about 3,600 |

## Repository state

PUSHED TO REMOTE: repo `elina-rao/roblox-blender-devos`, branch `main` (approved by the user 2026-12-14). Public, with release `v1.0.0` (published 2026-12-14) and an MIT `LICENSE` file (checked on GitHub 2026-12-15).
Nothing in the vault, the architecture audit or `~/Downloads` was modified. Changes outside the repo: the vault folder is set to iCloud "Keep Downloaded" (Finder) and was downloaded with `brctl download`. Studio test work ran in a scratch place file (`devos-test.rbxl` in the session scratch folder), not saved, not in any game.
