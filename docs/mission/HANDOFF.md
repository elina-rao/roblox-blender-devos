# HANDOFF: everything vault

Resume here after a restart. Branch `feat/everything-vault`, worktree `~/Developer/roblox-blender-devos-everything`, cut from `fix/exporter-improvements` (18 commits not on GitHub before this).

## Task
Make this the best all-in-one vault for Roblox Studio, Blender and FiveM, for any game. Main project now: a Norwegian rescue game on Roblox.

## Requirements (spec)
1. Finish the exporter branch; list unmerged branches; complete `CHANGELOG.md`.
2. Coverage map of every Roblox feature area from Creator Docs: COVERED / WEAK / MISSING, then fix WEAK and MISSING. Each area: when, how, code or steps, mistakes, how to test.
3. Rescue and roleplay: police, fire, ambulance, dispatch/MDT, sea rescue. Own names and designs only.
4. Check official Roblox, Blender and FiveM updates; date them; add an easy way to refresh later.
5. Inventory the vault and all installed skills; own notes with links, no copied packs.
6. Reuse past Discord research. No Discord automation. End with a short list of servers and channels.
7. Compare public vaults and skill packs: ADOPT / ADAPT / WATCH / SKIP.
8. Test in Studio and Blender; label the untested; list weaknesses; measure tokens before and after.
9. Rewrite README with install steps that work without `/plugin`, plus a paste-in prompt.
10. Recommend name and structure. Do not rename.

## Rules
Run `scripts/check.sh` before every commit. Push one new branch and open one PR (approved). Never merge, force push, delete branches or files outside the repo, install tools or send messages. No private names, no copied packs, no code run from downloads.

## Decisions
- Work continues on top of the exporter branch, so its commits ship in the same PR. The four open PRs (#4 to #7) are left alone and are not merged in here.
- PR #5 already has a vault updater, so this work adds a freshness check for the official docs instead of a second updater.
- Imported notes in `vault/11 LihFolk V2` stay unchanged. New notes sit beside them and say what is newer.

## Progress
- [x] Baseline: `scripts/check.sh` passed 2026-12-28 on `a097c8b`; vault 1,566 notes, 0 errors.
- [x] 1 Exporter branch: self-test passes; `CHANGELOG.md` covers its commits. Not done: importing the new FBX in Studio (Studio uploads assets on import, needs a yes).
- [x] Code: 15 modules in `roblox-template/src/shared/Kit/`. Pure ones in `tests/Kit.spec.luau`; 25 Studio checks in `tests/studio/KitTest.server.luau` (build `kit-test.project.json`, press Play, about 25 s). All passed 2026-12-29 after the review fixes, Studio 0.751.
- [x] `check.sh` runs its steps at the same time (about 6 s) and still fails when one step fails (tested).
- [x] 4 (most) Engine guides in `vault/18 Engine Guides/`; 5 rescue notes in `vault/12 Roleplay Systems/`; FiveM in `vault/19 FiveM/`.
- [x] 2 Coverage map (`vault/00 Dashboards/Roblox Coverage Map.md`, 81 areas, all with a note) and five gap guides
- [x] 4 (rest) ten stub notes in `vault/08 Coding/`, three in `vault/07 VFX/`; `scripts/check_note_code.py` runs their code
- [x] 6 Blender 5 changes note, FiveM 2026 note, Norwegian police fact corrected
- [x] 6 (rest) `scripts/check_updates.py` with snapshot in `docs/research/`; change detection tested
- [x] 7 Comparison of public packs, in `vault/10 Reference Workflows/`
- [x] 5 `Installed Skills Map.md` (157 skills) and `Vault Inventory.md`
- [x] 8 Token measurement and weakness list in `docs/reports/EVERYTHING_VAULT_REPORT.md`
- [x] New notes registered; plugins built; vault tests pass
- [x] 9 README; 10 name advice (in the report); `CHANGELOG.md`; final Opus review, all findings fixed
- [x] Secret and privacy scan, branch pushed, PR #9 open (not merged); 40 new and 17 unchanged notes copied to the Documents vault. `00 Home.md`, `AGENTS.md` and `Reference Workflows MOC.md` there differ and were left alone

## Unmerged work elsewhere (left alone)
PR #4 synthesis, PR #5 vault updater, PR #6 Discord resource catalogue, PR #7 studio-build skill. The branch docs/pr8-exporter-verification has 1 pushed commit and no PR.

## Needs the owner
FBX import test in Studio (uploads), voice radio listening test with two people, SLIM test in a published place, dragging the lever by hand.

## Private working files (git-ignored `local/` in this worktree)
- `a.txt` to `e.txt` + `install.py`: sources of the new notes. Editing a note directly is fine; running `install.py` again overwrites them.
- `pages.txt`: 1,056 Creator Docs pages. `cov.py` + `terms.json`: counts API names in the vault. `bp.json`: official best practices.
- `baseline.txt`: check output before this work.

## Facts for the remaining work
- Vault size before: 1,566 notes; `INDEX_SLIM.md` 31.8k words, `INDEX.md` 52.8k words (both inside `vault/11 LihFolk V2`). Search quality: `python3 -I scripts/vault_search_eval.py`; add cases for the new notes.
- Stub notes should become short and useful: core rules, code, mistakes, test, and a link to the matching LihFolk note. Find it with `python3 vault/_tools/vault.py search "..."`.
- Coverage areas: use the list in the task above, plus what `pages.txt` shows. COVERED needs a note with how-to and code; name the note.
- Update checker idea: fetch `https://create.roblox.com/docs/llms.txt`, `https://create.roblox.com/docs/best-practices.json` and `https://create.roblox.com/docs/en-us/updates/<date>.md`, compare with a saved snapshot, and print new pages, new features and notes that use a deprecated API. Standard library only. Say how to run it in the README. PR #5 already updates the vault itself.
- The Documents vault has generated duplicates (" 2.md", " 3.md") in `.plugins/` from iCloud. Report them, do not delete.
- Studio testing: use a separate window with a file in the scratch folder. Never touch the owner's open place "Place2".

## Release 1.1.0 (2026-12-29, branch release/1.1.0)
- Contains PR 9, PR 5 and, through PR 5, all four commits of PR 4 (documents only: research summary, reference-workflow additions, Studio checklist, pause of automated Discord research). Conflicts in the workflow file, changelog and README are fixed.
- Tested: edited 1.0.0 vault and a copy of a real vault updated to the built zip, no user content lost, rollback exact; clean update equals a fresh 1.1.0; plugin 1.0.0 to 1.1.0 in an isolated Claude setup.
- Own-notes test in real Claude Code, 2026-12-29: the first README text failed (Claude skipped the official vault). Better wording gave 3 of 4, 3 of 4 and 5 of 6 runs. Fixed by letting the vault search cover both (`DEVOS_MY_NOTES`): 6 of 6.
- Open: owner's OK to merge, because a test failed on the way.
- Next phase must also cover: every skill, script and install path in Claude Code and Codex, on macOS and Windows (GitHub Windows runners).
- After the merge: tag v1.1.0, build with `scripts/build_vault_release.sh`, attach the zip and `update.py`.
- Then: plan for the next phase, wait for the owner's go. Inputs: vault-inbox folder (did not exist on 2026-12-29), past research, public links. No Discord access.

## After 1.1.0 (2026-12-29, branch feat/cross-platform, PR 11, base main)
- 1.1.0 is published (PR 10 merged, `ddb8ffb`). Evidence: `docs/reports/VERIFICATION_REPORT.md`.
- Done on this branch: both apps on three systems, Obsidian plugin download, photo measuring in Blender, skills map, eight coding notes with run code, nine game profiles, FiveM saving guide, sixteen more projects compared, 30-question search test. What was tested where: `docs/reports/COMPATIBILITY.md`.
- Waiting for the owner: merge of PR 11; what to do with PR 6 (privacy: do not merge as it is) and PR 7 (take the two skill texts, not the hook).
- Not tested: Studio, Obsidian and a real model on Windows; `publish_place.py` against Roblox; FiveM guides on a server.
- Research inbox was empty. Private notes and downloads stay in the git-ignored `local/` folder.
