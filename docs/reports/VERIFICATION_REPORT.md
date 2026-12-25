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

## Repository state

PUSHED TO REMOTE: private repo `elina-rao/roblox-blender-devos`, branch `main` (approved by the user 2026-12-14). Not public, no releases, no licence file.
Nothing in the vault, the architecture audit or `~/Downloads` was modified. Changes outside the repo: the vault folder is set to iCloud "Keep Downloaded" (Finder) and was downloaded with `brctl download`. Studio test work ran in a scratch place file (`devos-test.rbxl` in the session scratch folder), not saved, not in any game.
