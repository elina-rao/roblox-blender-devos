---
title: Blender Exporter PR 8 Test Report
type: test-report
date: 2026-12-21
tags: [test, qa, blender, fbx, exporter]
project: Roblox Blender Dev OS
device: Mac, Blender 5.2.2 LTS (no Studio run yet)
result: pending
tested: no
status: untested
---

# Blender Exporter PR 8 Test Report

[PR #8](https://github.com/elina-rao/roblox-blender-devos/pull/8) fixes two bugs in the Dev OS Blender validator and exporter (`blender/devos_asset.py`). The fix is verified in Blender. **It has not been tested in Roblox Studio**, so the result stays `pending`.

## What PR 8 fixes

| Bug | Before | With PR #8 |
|---|---|---|
| Modifiers were not counted | A subdivided cube was reported as 12 triangles but exported 49,152 | Triangles and sizes are measured after modifiers |
| Scene Unit Scale shrank the FBX | A 4-stud cube at Unit Scale 0.01 passed and exported at 0.04 studs | The scene is rejected. With `--force`, the file still exports at 4 studs |

## Where the tested exporter came from

- The canonical checkout, `~/Developer/roblox-blender-devos`, was on PR #5's branch (`mission/vault-updater`). That branch does not contain the fix.
- The exporter was therefore taken directly from PR #8's commit `10e38af` (branch `fix/blender-validator-export-parity`), without switching branches.

## Test files

Folder: `~/Developer/devos-studio-import-tests-pr8/`. It stays outside the vault.

| Test | File | Expected studs | Expected triangles | Measured in Blender |
|---|---|---|---:|---|
| 1 Normal cube | `PR8_Test1_NormalCube.fbx` | 4 × 4 × 4 | 12 | 4 × 4 × 4, 12 |
| 2 Unit Scale 0.01 | `PR8_Test2_UnitScale001.fbx` | 4 × 4 × 4 | 12 | 4 × 4 × 4, 12 |
| 3 Array cube | `PR8_Test3_ArrayCube.fbx` | 12 × 4 × 4 | 36 | 12 × 4 × 4, 36 |

The folder also holds:

- `README.md`: the Studio import steps and an empty results table.
- One validator report (`.json`) per FBX, with its SHA-256.
- `blender-sources/`: the `.blend` scenes.

Test 2's report says `"ok": false`. That is expected: the validator rejects Unit Scale 0.01, and `--force` was used to check the exported size.

## Verified (2026-12-21)

- [x] The exporter source matches PR #8 commit `10e38af`.
- [x] All three files were exported, and their SHA-256 values match the reports.
- [x] The FBX files were independently re-imported and measured in Blender. Sizes and triangle counts match the table.
- [x] Exporting the same `.blend` files again with the `10e38af` exporter gives the same sizes and counts.
- [x] PR #8's Blender self-test passes locally, 28 of 28. CI does not run Blender.

Comparison with the exporter before the fix, on the same `.blend` files:

| Test | Old exporter | What the test shows |
|---|---|---|
| 1 | Same result | Control: normal assets are unchanged |
| 2 | FBX measured 0.04 studs, and the scene passed | Tests the Unit Scale fix |
| 3 | FBX was already 12 × 4 × 4 with 36 triangles, but the report said 12 | The fix is in the **report**. A correct Studio import of Test 3 does not prove it on its own |

## Pending: Roblox Studio

- [ ] Import all three files in Roblox Studio with the settings in the test folder's README
- [ ] Record each MeshPart's size after import
- [ ] Record Studio's polycount and any warnings
- [ ] Confirm that the exporter fix works in Roblox Studio, then set `result` here

The Studio import on 2026-12-14 (4 × 4 × 4 studs) used the exporter **before** this fix. It does not count as a test of PR #8.

## Not covered

- Collection instances are exported but not counted in the report.
- Origin, normal, non-manifold, UV and material checks look at the mesh before modifiers.
- Armatures and animation export are untested.

## References

- [PR #8: Fix Blender validator](https://github.com/elina-rao/roblox-blender-devos/pull/8) — pull request · code, self-tests and the Studio checklist

Links: [[Projects MOC]] · [[Modeling for Roblox]] · [[QA and Testing Practice]] · [[00 Home]]
