---
name: building-design
description: 'Plan Roblox buildings and interiors as real, usable spaces: program, floor plans on a stud grid, circulation, scale, modular kit, materials and lighting; and turn reference photos, videos or floor plans into a buildable plan. Use for "design a police station/hospital/house", "floor plan", "interior", "make this building from this photo", "is this to scale".'
---
Paths below are relative to the Dev OS root. In the Claude Code plugin that is `${CLAUDE_PLUGIN_ROOT}`. Otherwise it is the folder that contains the `.claude/skills/` folder this file is in.

# Building design

First, search the vault for the topic with the `vault-research` steps (2–4 Roblox terms, e.g. "police station layout", "modular building") and read the best matching section. Skip only for a one-line fact you already have from the docs below. Cite the notes you use.

Read only what the task needs:
- Always: `docs/standards/BUILDING_AND_INTERIOR_DESIGN_STANDARD.md` §1–2 (scale and dimensions).
- New building or interior: `docs/workflows/ARCHITECTURAL_PLANNING_WORKFLOW.md` and standard §4 (room programs).
- Reference images or video: `docs/workflows/REFERENCE_TO_ROBLOX_BUILD_WORKFLOW.md` first. Open every image yourself; label each fact OBSERVED / MEASURED / ESTIMATED / UNKNOWN. Measure and compare with `blender/reference_match.py` (steps 4 and 10).
- Kit pieces: standard §3; modelling goes to `blender-roblox`.

Size the work (workflow table): a single room gets a short list; a hospital gets the full plan.

Output, in order: brief → room schedule (studs, 4-stud grid) → adjacency graph (Mermaid) → floor grids → section heights → kit list → materials and lights → verification plan.

Checks before you finish:
- Touch sizes use 1 m = 3.57 studs; space sizes add 25–50 %.
- Every room has a gameplay reason; routes for public, staff and special flows do not cross wrongly.
- Exterior windows and floors match the interior.
- Stairs: visual steps without collision plus an invisible ramp.
- Say what is `planned`. Only a walk test in Studio makes it `tested`.
