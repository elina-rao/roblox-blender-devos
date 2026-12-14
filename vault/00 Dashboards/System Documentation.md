---
title: System Documentation
date: 2026-12-13
tags: [dashboard, system, documentation]
status: untested
cssclasses: [filhao-dashboard]
---

# System Documentation

How the Filhao Roblox Development OS is put together. Written 2026-12-13 after the initial setup; items marked *manual* need a human step.

## Architecture

- **Filhao** (this vault) is the only main vault.
- **LihFolk V2** knowledge lives in `11 LihFolk V2/` (about 1,300 notes, CC BY 4.0, see [[ABOUT THIS IMPORT]]). The LihFolk **Claude Code plugin** (skills, commands, hooks) stays installed separately; its code is not copied here.
- **Claude Code** reads the vault through [[AGENTS]] and the `filhao-*` skills in `.claude/skills/`.
- **Obsidian** is the interface; **Roblox Studio** is where things get built and tested.

## Folder map

| Folder | Purpose |
|---|---|
| `00 Dashboards/` | live dashboards and system docs |
| `01`-`08` | original Filhao research: games, design, 3D, UI, animation, audio, VFX, coding |
| `09 Visual References/`, `10 Reference Workflows/` | image boards and planning workflows |
| `11 LihFolk V2/` | imported LihFolk knowledge (attribution required) |
| `12 Roleplay Systems/` | RP design guidance |
| `13 Environment Building/` | reference-to-Roblox workflow |
| `14 Projects/` | your projects and daily logs |
| `15 Engineering Practice/` | standards and checklists |
| `_Templates/`, `_Templates/Dev OS/` | core-template notes and Templater templates |
| `_Media/`, `_Data/`, `_tools/` | media, JSON snapshots, vault tooling |
| `.plugins/`, `.claude-plugin/` | generated Claude Code plugin marketplace (do not edit by hand) |
| `.claude/skills/` | the nine `filhao-*` skills |

## Obsidian setup

| Item | Setting |
|---|---|
| Theme | Minimal, dark base, Filhao palette from the snippet |
| CSS snippet | `filhao-dev-os` (enable per note with `cssclasses`: `filhao-home`, `filhao-moc`, `filhao-dashboard`) |
| Community plugins | Dataview, Templater, QuickAdd, Style Settings, Homepage, Omnisearch, Tasks, Kanban |
| Homepage | `00 Home` |
| Templates | core Templates = `_Templates`; Templater = `_Templates/Dev OS` |
| Daily notes | `14 Projects/Daily Logs`, template `Daily Dev Log` |
| Hotkeys | Alt+T insert template · Alt+Ctrl+N new from template · Alt+Ctrl+H homepage · Alt+Ctrl+O Omnisearch |
| Graph | LihFolk and templates hidden by filter, colour per area |

*Manual:* turn off **Restricted mode** (Settings → Community plugins → Turn on community plugins) and restart Obsidian once so the plugins load. In Style Settings, review the Minimal options if you want a different accent.

**Property conventions** (used by dashboards): `type` (project, task, bug, asset, luau-system, rp-system, building-reference, test-report, research, architecture-spec), `state`, `asset_status` (planned, generated, tested), `project`. Knowledge notes keep `status` (researched, untested, verified, stub) as defined in [[AGENTS]].

## Claude Code skills (in `.claude/skills/`)

| Skill | Use for |
|---|---|
| `filhao-architecture-builder` | designing buildings and structures from a brief |
| `filhao-reference-to-roblox` | the 14-stage photo-to-Roblox workflow |
| `filhao-rp-developer` | RP systems (police, EMS, MDT, jobs, housing) |
| `filhao-luau-engineer` | structure and implementation of Luau systems |
| `filhao-security-auditor` | exploit and security review |
| `filhao-ui-designer` | Roblox UI and UX |
| `filhao-environment-designer` | 3D environments, materials, lighting, terrain |
| `filhao-performance-auditor` | measured performance review |
| `filhao-qa-tester` | test plans, bug reports, release gates |

They delegate implementation details to the LihFolk plugin skills (for example `lihfolk:roblox-secure-remotes`) rather than duplicating them.

## Maintenance

- After adding notes under folders covered by plugin globs, regenerate with `python _tools/build_plugins.py` (requires Python; not installed on this PC when this was written). New folders 00 and 12-15 are outside the globs.
- Back up before bulk changes. The setup backup is in `Documents\Filhao-Backups\`.
- LihFolk licence: free to use in games; do not re-upload, resell or repackage the vault, plugin or assets.

Links: [[00 Home]] · [[Getting Started]]
