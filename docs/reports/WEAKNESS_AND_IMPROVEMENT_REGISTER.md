# Weakness and Improvement Register

Also covers: DEVELOPMENT_CAPABILITY_AUDIT, PRIORITY_ROADMAP. This file is the Dev OS task list (see git policy).

## Capability audit

| Area | Before (audit 2026-12-14) | Now | Rating |
|---|---|---|---|
| Roblox roleplay | 10 short untested notes | + cross-system research doc, `roleplay-systems` skill with a feature template | Documented, not proven in a game |
| Architecture / buildings | 1 scale note, archetypes | Building standard (official scale, dimension table, 11 room programs, budgets), planning workflow | Documented; walk test pending |
| Reference images | Vault workflow | Labelled analysis workflow (OBSERVED/MEASURED/ESTIMATED/UNKNOWN), measuring table, output template | Documented; not run on a real reference |
| Interiors | — | Realism checklist, adjacency rules | Documented |
| Blender | Prose rules, one GLB | Validator + exporter, 28 passing tests (PR 8, 2026-12-21) | Tested in Blender |
| Blender → Roblox | Untested | Contract from Roblox docs; FBX round trip at stud scale | Blender side tested. Studio import of a 4-stud cube passed 2026-12-14, before the PR 8 fix; import with the fix pending |
| Luau | Standards note | Template: strict, guarded remote, 16 passing unit tests, lint, format, Rojo build | Tested outside Studio |
| Security | Checklist | `Guard` module (NaN, type, allowlist, rate) + pattern in template | Unit-tested |
| Performance | Checklist | Budgets in standard; validator enforces tris/materials | Partial |
| UI/UX | Vault notes | Unchanged | Not improved this run |
| Multiplayer | Notes | RP doc §4 authority table | Documented |
| GUI automation | Unknown | Assessed: read works, navigation blocked by Spaces | Partial |
| Testing | None runnable | `scripts/check.sh` runs everything | Tested |
| Claude Code context | 9 skills + plugin dupes, Windows paths | ~40-line core, 5 skills, progressive loading | Implemented |
| Knowledge management | Vault iCloud-evicted | Same problem returned | **Critical, open** |
| GitHub / version control | None | Public GitHub repo, policy, secret scan | Implemented |

## Register (open items first)

| # | Priority | Problem | Evidence | Fix | Status |
|---|---|---|---|---|---|
| W1 | CRITICAL | Vault files evicted to iCloud | was 2,504 dataless files | Finder "Keep Downloaded" set 2026-12-14; 0 dataless, folder pinned; search and tests run. Came back in `~/Documents/Roblox-DevOS-Vault` (2,023 files on 2026-12-21, downloaded again); set "Keep Downloaded" on that folder | REOPENED |
| W2 | HIGH | Studio import and playtest | Import, 1- and 2-player tests and Rojo live sync done 2026-12-14 | — | CLOSED |
| W3 | HIGH | Building dimensions | Walk test done 2026-12-14: corridor, door, stair to landing | — | CLOSED |
| W4 | HIGH | No GitHub remote; history only on this disk | Local repo | Private repo `elina-rao/roblox-blender-devos` created and pushed | DONE |
| W5 | MEDIUM | Discord research | Done 2026-12-14, read-only | See `docs/research/DISCORD_COMMUNITY_RESEARCH.md` | CLOSED |
| W6 | MEDIUM | Validator gaps: origin, normals, non-manifold | `devos_asset.py` | Added 2026-12-14: origin outside mesh, loose/3+-face edges, open COL_ meshes, inverted normals; 12/12 self-tests | CLOSED |
| W7 | MEDIUM | No first real game yet | Plan written 2026-12-14: `docs/plans/PLAYER_HOUSING_PLAN.md` (game: a new or existing Norwegian town RP) | User starts the game when ready | PLANNED |
| W8 | MEDIUM | `luau-lsp` type checking | Installed 1.71.0 via Rokit 2026-12-14 (user approved trust) | `scripts/check.sh` runs it on the template; a deliberate type error is caught | CLOSED |
| W9 | LOW | Old `filhao-*` skills still in the vault, broken on Mac | vault `.claude/skills` | Leave (vault is upstream-tracked) or delete locally if the user wants | DEFER |
| W10 | LOW | Vault search quality | `scripts/vault_search_eval.py`: hit@1 4/10, hit@3 7/10 for long everyday questions; Roblox terms found 10/10 | `vault-research` skill now says to search with Roblox terms | CLOSED |
| W11 | LOW | No hooks enforcing rules | ADR-07 | Add a hook only when a rule is broken in practice | DEFER |
| W12 | — | Proprietary packs could leak into a repo | licences | `.gitignore` blocks zip/blend/fbx/glb; CLAUDE.md rule 7 | DONE |
| W13 | — | Blender `.pyc` App Management block | earlier mission | `dont_write_bytecode` in every command | DONE |

## Roadmap

1. **Now (user, minutes):** fix W1; open Studio with a test place.
2. **Next session (Standard):** Studio import of the three PR 8 test files (W16). The first test-cube import (W2) was done 2026-12-14.
3. **First game (Deep):** copy the template, build the RP slice step 1 from the research doc, one building through the full planning workflow.
4. **Then:** Discord pass (W5), validator upgrades (W6), luau-lsp (W8).
| W14 | MEDIUM | Vault check errors | Was 230. Causes: checker skipped `11 LihFolk V2` as a link target (~170 false "missing link"); `.claude` skill files checked as notes (63); 11 templates lacked `status` | Fixed 2026-12-14 in `_tools/vault.py` + new test; `status: stub` added to templates; now 0 errors, 8/8 tests. Backup: `~/Developer/vault-backups/vault-meta-fix-20261214-152700.tar.gz` | CLOSED |
| W15 | LOW | 3D Importer defaults to "Upload to Roblox" | Seen in Studio 2026-12-14 | Pipeline doc now says to untick it for tests | CLOSED |
| W16 | HIGH | Validator ignored modifiers and scene Unit Scale | Subdivided cube passed as 12 triangles, exported 49,152; 4-stud cube at Unit Scale 0.01 exported at 0.04 studs | Fixed in PR 8 (`10e38af`), verified in Blender 2026-12-21; Roblox Studio import test pending | OPEN |
