---
title: Installed Skills Map
date: 2026-12-28
tags: [dashboard, skills]
status: researched
---

# Installed Skills Map

Which Claude Code skill to call for which job, and which note to read with it. A snapshot of one machine on 2026-12-28: 157 personal skills and 26 plugins. Only names are listed. Skill content stays with its owner.

Call a skill with `/skill-name`, or ask for it by name. Personal skills live in `~/.claude/skills/<name>/`; plugins are managed with `/plugin`. You may not have all of them.

`*` marks a proprietary pack: use it locally, never copy it into a repository.

## Roblox

| Job | Skills | Read with it |
|---|---|---|
| Start and plan a game | `create-roblox-game`, `roblox-build-orchestrator`, `roblox-game-development-lifecycle`, `game-feasibility`, `roblox-to-prd`, `roblox-to-issues`, `roblox-triage` | [[What Every Roblox Game Needs]] |
| Ideas and market | `roblox-game-ideas`, `roblox-game-ideas-sypho`, `roblox-market-research`, `roblox-genre-patterns` | [[Genre Playbooks]] |
| Code and architecture | `roblox-code`, `roblox-luau-architecture`, `roblox-code-maintenance-refactor`, `roblox-debugging-bugfix`, `roblox-studio-workflow`, `roblox-library`, `roblox-skills-setup`, `setup-roblox-skills` | [[Project Architecture and Frameworks]] |
| Data, economy, security | `roblox-datastore-persistence`, `roblox-security-economy`, `roblox-economy-balancing`, `roblox-exploit-fuzzer`, `roblox-creator-store-security-audit` | [[Data Saving and Player Profiles]] |
| Gameplay systems | `roblox-combat-systems`, `roblox-boss-maker`, `roblox-quest-progression-systems`, `roblox-social-systems`, `roblox-admin-tools-observability` | [[Coding MOC]] |
| World and maps | `roblox-world-level-design`, `roblox-map`, `roblox-biome-zones`, `roblox-map-builder` * | [[Environment Building MOC]] |
| Models, textures, assets | `roblox-3d-model`, `roblox-asset-pipeline`, `roblox-texture-gen`, `lihfolk-stud-voxel` *, `show-model`, `cosmic-egg-modeling`, `asset-exact-edit` | [[3D Assets MOC]] |
| Animation and cutscenes | `roblox-animation`, `xyzins-r6-animation`, `roblox-animation-audio-feedback`, `roblox-cutscene`, `folk-combat-animation` * | [[Animation MOC]] |
| Effects and audio | `roblox-vfx`, `roblox-audio`, `roblox-sfx` | [[VFX MOC]] |
| UI and UX | `roblox-ui`, `roblox-ui-implementation`, `roblox-game-ux`, `roblox-localization-accessibility`, `folk-stud-ui` *, `folk-pet-sim-ui` *, `folk-toybox-ui` * | [[UI MOC]] |
| Testing and performance | `roblox-playtest-qa`, `roblox-mobile-playtest`, `roblox-performance-optimization`, `roblox-game-health` | [[Performance Audit Checklist]] |
| Release, live ops, growth | `roblox-release-operations`, `roblox-liveops`, `roblox-liveops-roadmap`, `roblox-publishing-discovery`, `roblox-retention-monetization`, `roblox-monetization-optimization`, `roblox-growth-marketing`, `roblox-analytics-instrumentation`, `roblox-community-ops`, `roblox-policy-compliance` | [[Release and Rollback Runbook]] |

## Blender

| Job | Skills |
|---|---|
| Core, scenes, automation | `blender-core`, `blender-scene-setup`, `blender-pipeline-automation`, `blender-addon-development`, `blender-live-mac` |
| Modelling | `blender-hardsurface-modeling`, `blender-sculpting`, `blender-retopology-uv`, `blender-geometry-nodes`, `blender-environment-kits`, `blender-clothing`, `blender-hair-grooming`, `blender-gaussian-splats` |
| Materials, light, render | `blender-pbr-materials`, `blender-texture-baking`, `blender-lighting-lookdev`, `blender-rendering`, `blender-compositing`, `blender-stylized-npr`, `blender-camera-framing` |
| Rigging and motion | `blender-character-rigging`, `blender-animation`, `blender-facial-shapekeys`, `blender-simulation`, `blender-weather-fx` |
| Checks and export | `blender-asset-qa`, `blender-game-optimization`, `blender-export-pipelines`, `blender-video-editing` |

Read with them: [[Modeling in Blender for Roblox]] and [[Blender 5 Changes for Roblox Work]].

## Other

| Job | Skills |
|---|---|
| FiveM | `fivem-security-audit` |
| Web, design, motion | `awwwards`, `color-expert`, `web-design-guidelines`, `motion`, `motionsites-web-builder`, `janim`, `vercel-cli-with-tokens`, `vercel-composition-patterns`, `vercel-optimize`, `vercel-react-best-practices`, `vercel-react-native-skills`, `vercel-react-view-transitions`, `deploy-to-vercel` |
| three.js | `threejs-animation`, `threejs-asset-pipeline`, `threejs-fundamentals`, `threejs-geometry`, `threejs-interaction`, `threejs-lighting`, `threejs-loaders`, `threejs-materials`, `threejs-performance`, `threejs-postprocessing`, `threejs-react-three-fiber`, `threejs-shaders`, `threejs-textures` |
| Writing, thinking, handover | `writing-guidelines`, `write-a-skill`, `handoff`, `jury`, `swarm-it`, `iias`, `mega-cook`, `make-no-mistakes`, `rageprompt`, `zoom-out`, `4ghouls-prompter`, `above-my-paygrade`, `fire-yourself`, `scold-them`, `save-the-ocean` |
| Video and documents | `video-understanding`, `watch-video`, `powerpoint-morph-verify` |
| Monitoring | `api-monitoring`, `brand-monitoring`, `domain-monitoring`, `file-integrity-monitoring`, `public-status-page`, `review-monitoring`, `social-media-monitor`, `synthetic-monitoring`, `visual-regression-testing`, `localization-testing` |
| Personal notes tools | `ask-my-brain`, `make-my-folders`, `tag-my-record`, `obsidian-brain` |

## Plugins

| Job | Plugins |
|---|---|
| This repository | `roblox-devos` |
| Design and frontend | `frontend-design`, `frontend-slides`, `impeccable`, `interface-design`, `taste-skill`, `ui-ux-pro-max`, `emil`, `gsap-skills`, `bang-motion`, `motionsites-web-builder`, `antialgorithm` |
| Engineering | `fullstack-dev-skills`, `codex`, `ponytail`, `headroom`, `headroom-skill`, `headroom-snip` |
| Notes, learning, writing | `claude-obsidian`, `claude-tutor`, `unslop`, `academy-guide` |
| Documents, examples, other | `document-skills`, `example-skills`, `ecom-skill`, `watch-video` |

## Keep it current
`ls ~/.claude/skills` lists personal skills; `/plugin` lists plugins. When two skills overlap, prefer the one from this repository, then the most specific one.

Links: [[System Documentation]] · [[00 Home]]
