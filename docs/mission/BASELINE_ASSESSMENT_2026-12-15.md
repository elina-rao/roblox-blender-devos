---
title: BASELINE_ASSESSMENT_2026-12-15
date: 2026-12-15
tags: [devos, mission, baseline]
status: researched
---

# Baseline assessment — Roblox × Blender Development OS

Phase 1 of the mission. Read-only inspection; nothing was changed except this file.
Moved into the repository on 2026-12-15 after the workspace decision (ADR-18).

## 1. Key finding: two copies, one repository

| Location | What it is | Git | Evidence |
|---|---|---|---|
| `~/Developer/roblox-blender-devos` | The real project repository | Yes. Remote `origin` = `github.com/elina-rao/roblox-blender-devos`, branch `main`, tag `v1.0.0`, clean tree, HEAD `1131d41` = `origin/main` | `git remote -v`, `git status`, `git tag`, `gh repo view` |
| `~/Documents/Roblox-DevOS-Vault` (opened folder) | An unzipped copy of `~/Downloads/Roblox-DevOS-Vault-1.0.0.zip` (built 2026-12-14 18:53, 3,143 files) | **No** `.git` | `ls -la`, `unzip -l` |
| `~/Documents/Roblox-Obsidian-Vault-2.5.0/…` | The working Obsidian vault that `scripts/sync_vault.sh` copies into the repo's `vault/` | No | `scripts/sync_vault.sh` default `SRC` |

- The GitHub repository is **public** (visibility PUBLIC) with a published release **v1.0.0** (2026-12-14T17:54Z). Earlier reports call it private; that is now outdated.
- The opened folder's `CLAUDE.md` points at `.claude/skills/filhao-*`, which do not exist in this copy (the sync excludes `.claude/`). The installed `roblox-devos` plugin replaces them.
- The Documents copy reads very slowly (a full `vault.py check` exceeded 200 s; `brctl` says it is not an iCloud zone). The repo copy at `~/Developer` was set up outside iCloud on purpose.

**Consequence:** working in the opened folder would create exactly the disconnected second copy the mission forbids. See "Decision needed".

## 2. What exists (repository `roblox-blender-devos`)

| Area | Contents | State |
|---|---|---|
| Core agent rules | `CLAUDE.md` (~40 lines): task sizing, 7 rules, approval list | Implemented |
| Skills | `.claude/skills/`: `vault-research`, `roleplay-systems`, `building-design`, `luau-engineering`, `blender-roblox` (19–26 lines each) | Implemented; well-formed check passed 2026-12-14 |
| Plugin marketplace | `.claude-plugin/`: `roblox-devos` + 11 vault topic plugins; SessionStart hook | Released 1.0.0; installed on this Mac |
| Standards | Building and interior standard (1 stud = 28 cm, dimension table, 11 room programs) | Walk-tested in Studio 2026-12-14 |
| Workflows | Architectural planning; reference-to-Roblox | Documented; reference workflow not run on a real building |
| Blender pipeline | `blender/devos_asset.py` validator/exporter, 12 self-tests | Tested in Blender 5.2.2; Studio import verified |
| Roblox template | Rojo project, `Guard` module, example remote, 16 Luau tests, StyLua, Selene, luau-lsp | Tested, incl. 2-player Studio test |
| Vault | `vault/`: Filhao2019 v2.5.0 (MIT) + LihFolk V2 (CC BY 4.0, unchanged) + Dev OS folders 12–15; ~1,566 notes, 30 media with checksums | `vault.py check` 0 errors on 2026-12-14 |
| Checks | `scripts/check.sh` (tests, format, lint, Rojo build, Blender self-test, doc paths, secret scan); vault has `.github/workflows/vault-checks.yml` | Local script; **repo root has no `.github/`**, so no CI runs on the repo itself |
| Docs | architecture (system map, ADRs, git policy), reports (verification, weakness register, environment, resource inventory), research (RP, Discord), plans (player housing) | Current to 2026-12-14 |
| Licensing | `LICENSE` (MIT for original work), `CREDITS.md`, vault licences kept | Good |
| Private research | `local/` (gitignored): Discord and resource inventory `.private.md` | Kept out of Git — correct |

## 3. What works (evidence from `docs/reports/VERIFICATION_REPORT.md`, 2026-12-14)

Luau tests 16/16, lint and format clean, Rojo build, Blender validator 12/12, FBX round trip at 4.000 studs, Studio Play tests (1 and 2 clients), walk test, Rojo live sync, vault check 0 errors and 8/8 unit tests, vault search eval (Roblox-term queries 10/10; everyday questions hit@3 7/10).
These were not re-run today. Re-running `scripts/check.sh` is the first verification step once work starts.

## 4. Gaps against the mission

| Mission item | Current state | Gap |
|---|---|---|
| CHANGELOG (Keep a Changelog, SemVer, `[Unreleased]`) | Exists, but not in Keep a Changelog format; no `[Unreleased]` | Reformat without inventing history |
| ROADMAP.md | Roadmap lives inside the weakness register; partly stale (lists closed items as "next") | Create `ROADMAP.md` from real state |
| CONTRIBUTING, SECURITY, CODE_OF_CONDUCT | Missing | Add CONTRIBUTING and SECURITY; CoC only if it serves a purpose |
| Issue / PR templates | Missing | Add small ones |
| CI on the repo | None (vault CI file exists only inside `vault/`, which GitHub does not run) | Add a lightweight workflow that runs the parts of `check.sh` that need no Studio/Blender |
| Mission tracking files (MISSION_STATUS, NEXT_ACTIONS, DECISIONS, …) | Partly covered by existing reports (ADRs, verification, inventory, register) | Add only the missing ones; reuse existing files |
| Skill registry | Skills listed in README/CLAUDE.md, no registry with status | Add |
| Prompt library | None | Build |
| Research skills (Discord, archive inspection, licence review, synthesis) | Only `vault-research` | Build cohesive research skills |
| Blender skill depth | One skill, 20 lines | Expand (Geometry Nodes, UV, rigging, export) with references |
| Discord research | One read-only pass, 4 communities, attachments not opened | Deep extraction not done |
| Resource inventory | Public 28 lines + private 61 lines | Missing the status model the mission asks for |
| Stale facts | Reports say repo is private, "no releases", sync script points to an old path | Correct |

## 5. What should stay unchanged

- The `vault/` licensing split and the rule never to edit `11 LihFolk V2`.
- `CLAUDE.md`'s small core and progressive skill loading (verified ~605 tokens).
- The `local/` private-research pattern and the `.gitignore` blocks on archives and 3D files.
- The evidence labels (VERIFIED FACT … NEEDS VERIFICATION) and result labels (planned / generated / tested / verified).
- MIT licence for original work.

## 6. Limits that apply to the later phases

- **Downloads:** every file download needs your explicit approval with name, source and size. Bulk downloading of community attachments cannot run unattended.
- **Discord:** research is read-only through the desktop app (computer use). Nothing is sent. It is slow and uses a lot of plan usage per channel.
- **Publishing:** the repo is public. Commits stay local until you approve a push. No tags or releases without approval.
- **Private content:** Discord findings stay in `local/` (gitignored); only paraphrased, unattributed patterns go in public docs.

## 7. Decision needed

Where should all mission work live?

1. **Recommended:** the Git repo `~/Developer/roblox-blender-devos`. The opened Documents folder stays a read-only copy (or is removed later by you). Vault edits go into the repo's `vault/`, and `sync_vault.sh` is fixed so it can no longer overwrite them from an old path.
2. The opened folder, made into a clone of the same GitHub repo. This needs moving the current folder aside first.
