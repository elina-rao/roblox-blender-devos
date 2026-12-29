---
title: Installed Skills Map
date: 2026-12-29
tags: [dashboard, skills]
status: researched
---

# Installed Skills Map

Which Claude Code skill to call for which job, and which note to read with it. A snapshot of one machine on 2026-12-29. Only names are listed. Skill content stays with its owner.

Call a skill with `/skill-name`, or ask for it by name. Personal skills live in `~/.claude/skills/<name>/`; plugins are managed with `/plugin`. You may not have all of them.

`*` marks a pack that is proprietary or has no licence we could find: use it locally, never copy it into a repository.

## Where several overlap, start here

Compared on 2026-12-29 from their descriptions, structure and spot checks. **None of them was tested side by side**, so this is a starting point and not a ranking of quality. "This repo" means a skill from `roblox-devos`.

| Job | Start with | Take another when |
|---|---|---|
| Make a whole game | `create-roblox-game` (long, with gates) | `roblox-game-development-lifecycle`: you only want to know the next step |
| Write Luau | `luau-engineering` (this repo): its template, tests and vault | `roblox-code`: a Knit project, or its list of traps |
| City roleplay systems | `roleplay-systems` (this repo) | `roblox-quest-progression-systems`: quests and levels |
| Security | `roblox-security-economy` to design it, `roblox-exploit-fuzzer` to attack it while running | `fivem-security-audit`: FiveM only |
| Economy | `roblox-liveops` (simulates the numbers) | `roblox-economy-balancing`: on paper |
| Has it been done before? | `roblox-market-research` | `game-feasibility`: score one idea |
| Building or interior | `building-design`, then `blender-roblox` (both this repo) | `roblox-map-builder` *: a whole map of props. `lihfolk-stud-voxel` *: stud look |
| Prop from a photo | `blender-roblox` (this repo): it measures the match | `roblox-3d-model`: painted, rounder shapes. `meshy-3d-generation`: paid AI |
| Creature | `lihfolk-stud-voxel` * for stud look | `roblox-3d-model`: smooth look |
| Map | `roblox-map-builder` * | `roblox-map`: a greybox that must be proven walkable |
| Animation | `roblox-animation` for R15, `xyzins-r6-animation` for R6 | `folk-combat-animation` *: weapon combos |
| Cutscene | `roblox-cutscene` | `egg-hatch-show`: an egg reveal |
| Effects | `roblox-vfx` | |
| Sound | `roblox-sfx` | `roblox-audio`: the audio graph and debugging |
| UI | `roblox-ui` | `folk-stud-ui` *, `folk-pet-sim-ui` *, `folk-toybox-ui` *: those three looks |
| Thumbnails | `roblox-thumbnails` * | |
| Blender export to Roblox | `blender-roblox` (this repo) | `blender-export-pipelines`: skinned or animated. Its scale and direction settings differ from ours, so check the size after import |

## Checks to run on finished work (`rbx-*`)

The plugin `roblox-development-skills` * has 55 small checkers. You collect the numbers in Studio or Blender, the skill judges them. They fit after a build, not before.

| Area | Checkers (`rbx-` in front) |
|---|---|
| Building and maps | `map-kit-audit`, `route-clearance`, `route-progression`, `stair-profile`, `prop-support-audit`, `landmark-sightlines`, `spawn-travel-balance`, `checkpoint-recovery`, `reference-coverage` |
| Models and import | `import-calibration`, `uv-texel-density`, `material-bindings`, `pivot-sweep`, `asset-access-matrix` |
| Animation | `animation-loop-seam`, `foot-plant-drift`, `locomotion-rate-fit`, `rig-channel-coverage`, `dual-rig-contact`, `animation-layer-conflicts`, `animation-phase-retime`, `curve-easing-audit`, `motion-breakdown` |
| Camera and cutscenes | `camera-handoff-audit`, `cutscene-cue-audit`, `shot-timeline-audit`, `screen-direction-audit`, `prop-handoff-audit` |
| Effects and sound | `particle-peak-budget`, `beam-span-continuity`, `effect-window-audit`, `impact-grounding`, `vfx-cue-legibility`, `vfx-screen-overlap`, `vfx-texture-preflight`, `audio-peak-audit`, `spatial-audio-range` |
| UI | `ui-hit-bounds`, `ui-contrast-audit`, `localized-text-fit`, `gamepad-focus-paths` |
| Code and performance | `replication-audience`, `interaction-cardinality`, `character-resource-lifetime`, `streaming-reentry`, `round-transition-audit`, `instance-retention-audit`, `frame-time-regression` |
| Play feel | `movement-course`, `hit-feedback-agreement`, `npc-stuck-recovery` |
| Hair and clothing | `hair-volume-envelope`, `hair-lock-shape`, `hair-scalp-fit`, `wearable-pose-clearance` |

## Before you call one

- **Uploads.** `roblox-boss-maker`, `roblox-3d-model`, `roblox-animation`, `roblox-ui` and `create-roblox-game` can upload assets to your account as part of the work. Uploads are permanent. Say "ask me before any upload" when you start.
- **Windows only as written:** `cosmic-egg-modeling` (PowerShell).
- **Needs a paid account:** the `meshy-*` skills.

## Roblox

| Job | Skills | Read with it |
|---|---|---|
| Start and plan a game | `create-roblox-game`, `roblox-build-orchestrator`, `roblox-game-development-lifecycle`, `game-feasibility`, `roblox-to-prd`, `roblox-to-issues`, `roblox-triage` | [[What Every Roblox Game Needs]] |
| Ideas and market | `roblox-game-ideas`, `roblox-game-ideas-sypho`, `roblox-market-research`, `roblox-genre-patterns` | [[Genre Playbooks]] |
| Code and architecture | `roblox-code`, `roblox-luau-architecture`, `roblox-code-maintenance-refactor`, `roblox-debugging-bugfix`, `roblox-studio-workflow`, `roblox-library`, `roblox-skills-setup`, `setup-roblox-skills` | [[Project Architecture and Frameworks]] |
| Data, economy, security | `roblox-datastore-persistence`, `roblox-security-economy`, `roblox-economy-balancing`, `roblox-exploit-fuzzer`, `roblox-creator-store-security-audit` | [[Data Saving and Player Profiles]] |
| Gameplay systems | `roblox-combat-systems`, `roblox-boss-maker`, `roblox-quest-progression-systems`, `roblox-social-systems`, `roblox-admin-tools-observability` | [[Coding MOC]] |
| World and maps | `roblox-world-level-design`, `roblox-map`, `roblox-biome-zones`, `roblox-map-builder` * | [[Environment Building MOC]] |
| Models, textures, assets | `folk-treadmills` *, `meshy-3d-generation`, `roblox-3d-model`, `roblox-asset-pipeline`, `roblox-texture-gen`, `lihfolk-stud-voxel` *, `show-model`, `cosmic-egg-modeling`, `asset-exact-edit` | [[3D Assets MOC]] |
| Animation and cutscenes | `roblox-animation`, `xyzins-r6-animation`, `roblox-animation-audio-feedback`, `roblox-cutscene`, `folk-combat-animation` * | [[Animation MOC]] |
| Effects and audio | `roblox-vfx`, `roblox-audio`, `roblox-sfx`, `egg-hatch-show`, `roblox-thumbnails` * | [[VFX MOC]] |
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
| Roblox and 3D | `roblox-development-skills` *, `roblox-thumbnails` *, `folk-treadmills` *, `lihfolk-stud-voxel` *, `egg-hatch-show`, `meshy-3d-agent`, `claude-blender-live-6-team` |
| Design and frontend | `frontend-design`, `frontend-slides`, `impeccable`, `interface-design`, `taste-skill`, `ui-ux-pro-max`, `emil`, `gsap-skills`, `bang-motion`, `motionsites-web-builder`, `antialgorithm` |
| Engineering | `fullstack-dev-skills`, `codex`, `ponytail`, `headroom`, `headroom-skill`, `headroom-snip` |
| Notes, learning, writing | `claude-obsidian`, `claude-tutor`, `unslop`, `academy-guide` |
| Documents, examples, other | `document-skills`, `example-skills`, `ecom-skill`, `watch-video` |

## Keep it current
`ls ~/.claude/skills` lists personal skills; `/plugin` lists plugins. When two skills overlap, prefer the one from this repository, then the most specific one.

Links: [[System Documentation]] · [[00 Home]]
