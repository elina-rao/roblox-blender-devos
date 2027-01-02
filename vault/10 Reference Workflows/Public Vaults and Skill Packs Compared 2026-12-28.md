---
title: Public Vaults and Skill Packs Compared 2026-12-28
date: 2026-12-28
tags: [research, skills, comparison]
status: researched
---

# Public Vaults and Skill Packs Compared 2026-12-28

Which public vaults, skill packs and tools are worth using next to this vault. Licence, last change and file lists were read from GitHub on 28 December 2026. Nothing was installed or run, and the authors' own test numbers were not checked.

**Rule:** no licence means nothing may be copied. GPL code never goes into this MIT repository.

## Roblox

| Project | Licence | Verdict | Why |
|---|---|---|---|
| [Roblox/creator-docs](https://github.com/Roblox/creator-docs) | CC BY 4.0 text | **ADOPT** | the main source; search it, do not copy it |
| [studio-kits/roblox-agent-skills](https://github.com/studio-kits/roblox-agent-skills) | MIT | **ADAPT** | checks you can run: old APIs, remote fuzzing, save chaos |
| [TabooHarmony/roblox-brain](https://github.com/TabooHarmony/roblox-brain) | MIT | **ADAPT** | keeps only facts that models get wrong |
| [nonlooped/roblox-suite](https://github.com/nonlooped/roblox-suite) | MIT | **ADAPT** | tests the same task with and without the skill |
| [reliasdomi/roblox-agent-skills](https://github.com/reliasdomi/roblox-agent-skills) | MIT | **ADAPT** | splits results into verified, automated and unverified |
| [Chrrxs/robloxstudio-mcp](https://github.com/Chrrxs/robloxstudio-mcp) | MIT | **WATCH** | active; Roblox's own Studio MCP covers our needs |
| [Sleitnick/rbx-doc-search](https://github.com/Sleitnick/rbx-doc-search) | MIT | **WATCH** | local docs search |
| [spencerrios64/roblox-gamedev](https://github.com/spencerrios64/roblox-gamedev) | Apache-2.0 | **SKIP** | little that is new |
| [hope1026/weppy-roblox-mcp](https://github.com/hope1026/weppy-roblox-mcp) | own licence | **SKIP** | may not be copied |

## FiveM

| Project | Licence | Verdict | Why |
|---|---|---|---|
| [aggus19/fivem-skills](https://github.com/aggus19/fivem-skills) | MIT, bundled natives have none | **ADAPT** | best structure, dated version facts |
| [leminhhuy113/fivem-pro](https://github.com/leminhhuy113/fivem-pro) | MIT | **ADAPT** | good list of topics |
| [b3sty191/b3sty-skill](https://github.com/b3sty191/b3sty-skill) | MIT for own text | **ADAPT** | unsafe samples with an answer key |
| [ziyacivan/fivem-mcp](https://github.com/ziyacivan/fivem-mcp) | MIT | **WATCH** | useful once you run a server |
| [citizenfx/fivem-docs](https://github.com/citizenfx/fivem-docs) | none | **SKIP copying** | read online; it is the real source |
| [proelias7/fivem-skill](https://github.com/proelias7/fivem-skill) | none | **SKIP** | may not be copied |

## Blender

| Project | Licence | Verdict | Why |
|---|---|---|---|
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | MIT | **ADOPT** | the skill names match those installed here |
| [Sollumz](https://github.com/Sollumz/Sollumz) | GPL-3.0 | **ADOPT as a tool** | Blender to GTA V |
| [dcc-mcp/dcc-mcp-blender](https://github.com/dcc-mcp/dcc-mcp-blender) | MIT | **WATCH** | list of assembly mistakes |
| [dillydog580/animate-roblox-characters](https://github.com/dillydog580/animate-roblox-characters) | MIT | **ADAPT** | rig checks; quiet since July |

## Added 2 January 2027
Licence and file lists read; scripts scanned for network and shell calls. Nothing was run.

| Project | Licence | Verdict | Why |
|---|---|---|---|
| [arkypoo1/claudecar](https://github.com/arkypoo1/claudecar) | MIT with Commons Clause | **ADOPT as a tool** | real cars from photos; may not be sold, so linked only. See [[Real Cars From Photos]] |
| [RoDesignerAI/roblox-skills](https://github.com/RoDesignerAI/roblox-skills) | MIT | **WATCH** | 27 skills from idea to release; overlaps a lot with skills already installed, and promotes its own service |
| [dazacode/roblox-mcp-workflow](https://github.com/dazacode/roblox-mcp-workflow) | MIT | **WATCH** | Blender checks plus Studio diagnostics as data; finds Blender only through a path setting on Mac |
| [VynoxGames/claude-roblox-blender-skill-uiverse](https://github.com/VynoxGames/claude-roblox-blender-skill-uiverse) | MIT | **SKIP on Mac** | needs Windows and an NVIDIA graphics card |
| [105hua/roblox-ai-development-workflow](https://github.com/105hua/roblox-ai-development-workflow) | no licence file | **SKIP copying** | example setup for Studio and Blender connections |

### Now bundled as optional plugins
Copied with their licences into `third-party/` in the repository: AshExplained/roblox-skills, EL4CTEO/blender-skills, SyphoDev-yt/roblox-ai-skills, XyzinNyan/Xyzins-R6-Animation-skill, IllusionAC/Illusion-InputActionSystem, adnvli/vfxskill, flabagizza/get-references and flabagizza/vibecheck. Also two Luau modules: IllusionAC/Illusion-ScaleManager and JaddenHerron/geometry. Scanned for malware and searched for hidden instructions; not tested.

Second batch, same rules: cramjah-coder/Roblox-Lighting-CLAUDE-SKILL-Eureka-, 16kfrosty123-eng/roblox-mobile-ui-skills, arcade-kitten/roblox-art-pipeline, arcade-kitten/roblox-design-critic, christineandblake17-coder/blender-roblox-skills, mvvthw/roblox-icon-generator, xtrair/figma-to-roblox-ui, developingBAT/GameDoctor, JLKunakorn/roblox-glow-vfx, JLKunakorn/roblox-r15-animator, lelouchsvg/zekes-3d-modeling-skill, mjclavillas/roblox-3d-design-skills and game-tri-optimizer (no public repository found). Also three Luau modules: SamyBlue/Lightning-Beams, Swordphin/raycastHitboxRbxl and fraktality/spr. Scanned for malware and searched for hidden instructions and risky calls. Not run. In the last skill pack some paths in the text point to an `examples` folder, but its author published those files beside the skill.

### Linked only
Licence and size read through the GitHub API. The code was not read, except for Stud-UI-Clean-Roblox. The rows from n1cohh/vfx-forge to EgoMoose/Rbx-PSD-UI were also scanned for malware and hidden instructions.

| Project | Licence | Verdict | Why |
|---|---|---|---|
| [Vel136/Vetra](https://github.com/Vel136/Vetra) | MIT | **WATCH** | projectiles from a formula, with separate server and client solvers |
| [Vel136/Grove](https://github.com/Vel136/Grove) | MIT | **WATCH** | octree: find things near a point in 3D |
| [Vel136/Meadow](https://github.com/Vel136/Meadow) | MIT | **WATCH** | quadtree: the same in 2D |
| [Vel136/Stratix](https://github.com/Vel136/Stratix) | MIT | **WATCH** | hierarchical state machine |
| [Vel136/Fluix](https://github.com/Vel136/Fluix) | MIT | **WATCH** | object pool that grows and shrinks with use |
| [Vel136/Heln](https://github.com/Vel136/Heln) | MIT | **WATCH** | plays KeyframeSequence animations from code |
| [Vel136/Motix](https://github.com/Vel136/Motix) | MIT | **WATCH** | animation controller |
| [n1cohh/vfx-forge](https://github.com/n1cohh/vfx-forge) | MIT | **WATCH** | effects from a sentence or a clip, 236 Luau files; large |
| [TwitchFizzyyyz/roblox-vfx-skill](https://github.com/TwitchFizzyyyz/roblox-vfx-skill) | MIT | **WATCH** | anime-style effects with textures; overlaps the bundled effect packs |
| [lelouchsvg/fx-beta](https://github.com/lelouchsvg/fx-beta) | MIT | **WATCH** | hand-painted effect textures, and sounds cut from CC0 recordings |
| [sideicon/roblox-blender-animation-vfx-skill](https://github.com/sideicon/roblox-blender-animation-vfx-skill) | Apache-2.0 | **WATCH** | R15 and R6 animation from a clip; 39 MB |
| [patch-gg/pixelfx](https://github.com/patch-gg/pixelfx) | MIT | **WATCH** | 244 pixel-art effects in JavaScript; its skill suggests an installer piped into the shell, so skip that step |
| [flyxz-studio/Roblox-Monster-Pack](https://github.com/flyxz-studio/Roblox-Monster-Pack) | MIT | **WATCH** | 21 animated monsters in one `.rbxm`; check its scripts before use |
| [rynalde/biblioteca-fauna](https://github.com/rynalde/biblioteca-fauna) | MIT | **WATCH** | 15 animal models as `.glb`, with the scripts that made them |
| [archieharris0n/StudUI-Roblox-Skill](https://github.com/archieharris0n/StudUI-Roblox-Skill) | MIT | **WATCH** | stud-style UI library; does not name who drew its 390 icons |
| [mytomoriapp-collab/roblox-craft-skills](https://github.com/mytomoriapp-collab/roblox-craft-skills) | MIT | **WATCH** | 8 skills tied to the author's own three-agent setup |
| [realmadafaka/ui-sentinel-roblox](https://github.com/realmadafaka/ui-sentinel-roblox) | MIT | **WATCH** | checks Roblox UI for layout faults |
| [maisamakife1-ai/studio-scene-audit](https://github.com/maisamakife1-ai/studio-scene-audit) | MIT | **WATCH** | one Luau script that audits a scene |
| [lukasdevahive/asset-janitor](https://github.com/lukasdevahive/asset-janitor) | MIT | **WATCH** | backs up your own assets; needs an API key |
| [pts1667/mixamo-2-roblox](https://github.com/pts1667/mixamo-2-roblox) | MIT | **WATCH** | Mixamo animations to Roblox rigs; Mixamo has its own terms |
| [science6uru/Spritely](https://github.com/science6uru/Spritely) | MIT | **WATCH** | sprite sheets from Blender |
| [UiUyHerrera/FigmaToRoblox](https://github.com/UiUyHerrera/FigmaToRoblox) | MIT | **WATCH** | Figma plugin to Roblox; installer scripts are for Windows |
| [EgoMoose/Rbx-PSD-UI](https://github.com/EgoMoose/Rbx-PSD-UI) | MIT | **WATCH** | Photoshop files to Roblox UI; archived since 2021 |
| [arjun988/blender-skills](https://github.com/arjun988/blender-skills) | MIT | **WATCH** | 190 Blender skills; likely overlap with the bundled pack |
| [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) | Apache-2.0 | **WATCH** | a checker for skills |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Apache-2.0 | **WATCH** | large collection for several engines |
| [TemporaryLooker22/Stud-UI-Clean-Roblox](https://github.com/TemporaryLooker22/Stud-UI-Clean-Roblox) | MIT | **SKIP copying** | its README says it was measured from a shipped simulator and does not say who owns that game |
| [NoobIsCool0/UI-Icon-Pack-Catalog](https://github.com/NoobIsCool0/UI-Icon-Pack-Catalog) | no licence file | **SKIP copying** | over 1,500 interface icons collected from several artists; ask each artist before you share them |
| [SnowSable/Roblox-VFX-Skill](https://github.com/SnowSable/Roblox-VFX-Skill) | own licence | **SKIP copying** | not an open licence |

## Ideas taken from them (own words, own code)

| Idea | Here |
|---|---|
| Code beside the notes that proves them | the kit in `roblox-template/src/shared/Kit/` with tests |
| Say what was tested and what was not | every new guide ends with it |
| One dated list of versions and sources | the update check for official docs |
| Search big docs, do not store them | links to the exact page |
| Same task with and without the vault | not done yet |

## How we compare
Stronger here: breadth, interface design, top-game studies, sea rescue, tested vehicle code. Weaker here: few automatic checks of the notes' code, FiveM is new and untested, and no measurement yet of whether the vault makes answers better.

## References
- The linked repositories — licence, date and file list through the GitHub API, 2026-12-28

See also: [[FiveM Ideas in Roblox]]

Links: [[Reference Workflows MOC]] · [[00 Home]]
