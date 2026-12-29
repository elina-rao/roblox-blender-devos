# Skill registry

Source of truth for the skills in `.claude/skills/`. Update it in the same change that adds, changes or deprecates a skill.
States: `implemented` (file exists, frontmatter valid) and `tested` (run on a real task, with evidence). Only the first is claimed below unless evidence is linked.

| Skill | Lines | Purpose (from its description) | State | Depends on |
|---|---|---|---|---|
| `blender-roblox` | 21 | Model, clean, validate and export Blender assets for Roblox (props, modular building kits, vehicles, furniture), including scale, naming, UVs, materials, triangle budgets and Studio import settings | implemented; frontmatter checked 2026-12-14 | `blender/devos_asset.py`, `docs/pipelines/BLENDER_TO_ROBLOX_PIPELINE.md` |
| `building-design` | 26 | Plan Roblox buildings and interiors as real, usable spaces: program, floor plans on a stud grid, circulation, scale, modular kit, materials and lighting; and turn reference photos, videos or floor plans into a buildable plan | implemented; frontmatter checked 2026-12-14 | `docs/standards/BUILDING_AND_INTERIOR_DESIGN_STANDARD.md`, `docs/workflows/` |
| `luau-engineering` | 25 | Write, review or structure Roblox Luau code: Rojo project layout, modules, client/server split, secure RemoteEvents, DataStores, performance, testing and linting | implemented; frontmatter checked 2026-12-14 | `roblox-template/`, vault |
| `roleplay-systems` | 19 | Design or review systems for a realistic Roblox city roleplay game: jobs, police, EMS, fire, crime, dispatch/MDT, economy, housing, vehicles, permissions, onboarding | implemented; frontmatter checked 2026-12-14 | `docs/research/ROLEPLAY_GAME_DEVELOPMENT_RESEARCH.md`, vault |
| `vault-research` | 24 | Search the local Roblox reference vault (Filhao + LihFolk V2 notes) before designing or coding a Roblox, Blender or game-design topic | implemented; frontmatter checked 2026-12-14 | `vault/_tools/vault.py` |
| `community-research` | 35 | Read Discord or other chat communities for Roblox and Blender knowledge, read-only, and record coverage | implemented 2026-12-15; not run on a real server yet; PAUSED for Discord (ADR-21) | `docs/mission/RESEARCH_COVERAGE.md`, Discord desktop app |
| `resource-inspection` | 31 | Inventory and safely inspect archives, repos, skill packs and add-ons, with licence and security review | implemented 2026-12-15; not run on a real archive yet | `docs/reports/LOCAL_RESOURCE_INVENTORY.md`, `CREDITS.md` |
| `knowledge-synthesis` | 25 | Combine sources into evidence-labelled conclusions and vault notes | implemented 2026-12-15; not run yet | `docs/mission/KNOWLEDGE_EXTRACTION.md`, `vault-research` |

## In both apps (2026-12-29)

All eight skills load in Claude Code and Codex on macOS, Windows and Linux: `scripts/test_portability.py` installs the plugin in each app and looks for every skill. That shows that a skill is found, not that its advice is good. In this round only `vault-research` was tried with a real model, on macOS. Details: `docs/reports/COMPATIBILITY.md`.

## Deprecated or removed

None.

## Planned (not built)

Deeper Blender skills, AI-workflow skills, skill tests. See `ROADMAP.md`.
