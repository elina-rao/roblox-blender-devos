---
name: blender-roblox
description: Model, clean, validate and export Blender assets for Roblox (props, modular building kits, vehicles, furniture), including scale, naming, UVs, materials, triangle budgets and Studio import settings. Use for "make this in Blender", "export to Roblox", "why is my mesh the wrong size", "asset pipeline".
---
Paths below are relative to the Dev OS root. In the Claude Code plugin that is `${CLAUDE_PLUGIN_ROOT}`. Otherwise it is the folder that contains the `.claude/skills/` folder this file is in.

# Blender → Roblox

First, search the vault for the topic with the `vault-research` steps (2–4 Roblox terms, e.g. "mesh import", "triangle budget") and read the best matching section. Skip only for a one-line fact you already have from the docs below. Cite the notes you use.

Read `docs/pipelines/BLENDER_TO_ROBLOX_PIPELINE.md` (contract table + steps). Key points:
- 1 Blender unit = 1 stud. Sizes from `docs/standards/BUILDING_AND_INTERIOR_DESIGN_STANDARD.md`.
- Names `SM_/SK_/COL_` + PascalCase; transforms applied; ≤ 4 materials; triangle budget per object.
- Validate and export headless with `blender/devos_asset.py` (command in the pipeline doc). Always include
  `--python-expr "import sys; sys.dont_write_bytecode = True"` on macOS.
- Scripted modelling: write a bpy script, run it headless, then validate. Do not hand-edit .blend files you cannot inspect.
- Model from a photo: measure it and compare the model from the same viewpoint with `blender/reference_match.py`, as in `docs/workflows/REFERENCE_TO_ROBLOX_BUILD_WORKFLOW.md` steps 4 and 10. Look at `side_by_side.png` before you say it matches.
- Studio import: Scale Unit = Stud, Forward = Front, Up = Top. The sidecar stays `exported-not-imported` until checked in Studio.

Blender: on macOS `/Applications/Blender.app/Contents/MacOS/Blender`; on Windows usually `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (look for the installed version). The self-tests pass with 5.2.2 LTS on macOS and Windows. After a Blender upgrade, re-run `scripts/check.sh`.
Licensed packs (folk-treadmills, roblox-map-builder, LihFolk voxel) may be used for the user's own work only; never copy them into a repo.
