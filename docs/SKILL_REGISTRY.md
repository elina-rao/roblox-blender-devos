# Skill registry

Source of truth for the skills in `.claude/skills/`. Update it in the same change that adds, changes or deprecates a skill.
States: `implemented` (file exists, frontmatter valid) and `tested` (run on a real task, with evidence). Only the first is claimed below unless evidence is linked.

| Skill | Lines | Purpose (from its description) | State | Depends on |
|---|---|---|---|---|
| `blender-roblox` | 20 | Model, clean, validate and export Blender assets for Roblox (props, modular building kits, vehicles, furniture), including scale, naming, UVs, materials, triangle budgets and Studio import settings | implemented; frontmatter checked 2026-12-14 | `blender/devos_asset.py`, `docs/pipelines/BLENDER_TO_ROBLOX_PIPELINE.md` |
| `building-design` | 26 | Plan Roblox buildings and interiors as real, usable spaces: program, floor plans on a stud grid, circulation, scale, modular kit, materials and lighting; and turn reference photos, videos or floor plans into a buildable plan | implemented; frontmatter checked 2026-12-14 | `docs/standards/BUILDING_AND_INTERIOR_DESIGN_STANDARD.md`, `docs/workflows/` |
| `luau-engineering` | 25 | Write, review or structure Roblox Luau code: Rojo project layout, modules, client/server split, secure RemoteEvents, DataStores, performance, testing and linting | implemented; frontmatter checked 2026-12-14 | `roblox-template/`, vault |
| `roleplay-systems` | 19 | Design or review systems for a realistic Roblox city roleplay game: jobs, police, EMS, fire, crime, dispatch/MDT, economy, housing, vehicles, permissions, onboarding | implemented; frontmatter checked 2026-12-14 | `docs/research/ROLEPLAY_GAME_DEVELOPMENT_RESEARCH.md`, vault |
| `vault-research` | 22 | Search the local Roblox reference vault (Filhao + LihFolk V2 notes) before designing or coding a Roblox, Blender or game-design topic | implemented; frontmatter checked 2026-12-14 | `vault/_tools/vault.py` |

## Deprecated or removed

None.

## Planned (not built)

Research skills (community research, resource and archive inspection with licence review, synthesis), deeper Blender skills, skill tests. See `ROADMAP.md`.
