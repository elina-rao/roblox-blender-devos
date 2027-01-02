# Credits

This project stands on other people's work. Thank you to everyone below.

## Bundled in this repository

### Roblox Obsidian Vault: Filhao2019
- Source: https://github.com/Filhao2019/Roblox-Obsidian-Vault (release v2.5.0)
- Licence: MIT (`vault/LICENSE`)
- What it is: the base of `vault/`: game studies, design, 3D, UI, animation, SFX, VFX, coding guides, the `_tools/vault.py` search tool, templates and per-topic Claude plugins in `vault/.plugins`.
- Changed here: `_tools/vault.py` resolves links into `11 LihFolk V2` and skips `.claude`; `status: stub` was added to the templates; Dev OS folders were added (listed in `LICENSE`).

### LihFolk Vault V2: LihFolk
- Source: https://github.com/lihfolk-cy/v2-vault, commit `43ba05dbad93e9ff4e4b06633d10260ca59f0602` (retrieved 2026-11-02)
- Licence: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ (`vault/11 LihFolk V2/LICENSE.md`)
- What it is: `vault/11 LihFolk V2/`, about 1,330 notes on Roblox engineering. **Copied unchanged.** See `ABOUT THIS IMPORT.md` there for what was left out on purpose (hooks, rig files, Obsidian plugin).
- Credit line: "LihFolk Vault V2" by LihFolk, CC BY 4.0.

### Roblox documentation media: Roblox Corporation
- Source: Roblox Creator Documentation
- Licence: CC BY 4.0 (`vault/_Media/ROBLOX-CC-BY-4.0.txt`)
- Files: `vault/_Media/Roblox/`, with checksums in `vault/_Data/visual-media-*.json` and per-file attribution in `vault/09 Visual References/Media Attribution and Reuse.md`.

### Community skill packs and Luau modules
Copied on 2 January 2027, from their public repositories unless the table says otherwise. Each folder has the original licence and a `SOURCE.md` with the full commit or file hash and what was left out.

| Folder | Source | Commit | Licence |
|---|---|---|---|
| `third-party/skill-packs/ashexplained-roblox-skills/` | [AshExplained/roblox-skills](https://github.com/AshExplained/roblox-skills) by AshExplained | `a3a7b940` | MIT |
| `third-party/skill-packs/blender-agent-skills/` | [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) by EL4CTEO | `b41afe28` | MIT |
| `third-party/skill-packs/syphodev-roblox-skills/` | [SyphoDev-yt/roblox-ai-skills](https://github.com/SyphoDev-yt/roblox-ai-skills) by SyphoDev | `cf6891a9` | own free licence |
| `third-party/skill-packs/xyzin-r6-animation/` | [XyzinNyan/Xyzins-R6-Animation-skill](https://github.com/XyzinNyan/Xyzins-R6-Animation-skill) by Xyzin | `d4fc526b` | MIT |
| `third-party/skill-packs/illusion-input-action-system/` | [IllusionAC/Illusion-InputActionSystem](https://github.com/IllusionAC/Illusion-InputActionSystem) by Illusion | `6399ffdf` | MIT |
| `third-party/skill-packs/vfxskill/` | [adnvli/vfxskill](https://github.com/adnvli/vfxskill) by adnvli | `f17b9a60` | MIT |
| `third-party/skill-packs/get-references/` | [flabagizza/get-references](https://github.com/flabagizza/get-references) by flabagizza | `21486361` | MIT |
| `third-party/skill-packs/vibecheck/` | [flabagizza/vibecheck](https://github.com/flabagizza/vibecheck) by flabagizza | `1de1c772` | MIT |
| `third-party/luau/illusion-scalemanager/` (UI scaling across screen sizes) | [IllusionAC/Illusion-ScaleManager](https://github.com/IllusionAC/Illusion-ScaleManager) by Illusion | `847e343a` | MIT |
| `third-party/luau/geometry/` (Bezier curves and geometry helpers) | [JaddenHerron/geometry](https://github.com/JaddenHerron/geometry) by JaddenHerron | `88294813` | MIT |
| `third-party/vaults/voxel-animal-pipeline/` (Obsidian vault and tools for voxel animals) | Voxel Animal Pipeline 0.1.0 by the Voxel Animal Pipeline authors; free download, no public repository found | file hash in `SOURCE.md` | code MIT, notes and images [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); examples under another licence left out |

- **SyphoDev Roblox Skills** come from the SyphoDev YouTube channel: https://www.youtube.com/@SyphoDev. They are free to use and share with that link. They may **not** be sold or put in a paid bundle, so this folder is not under this repository's MIT licence. Its `THIRD_PARTY_NOTICES.txt` covers the projects it builds on.

## Credited, not bundled

- **arkypoo1/claudecar** (https://github.com/arkypoo1/claudecar, MIT with Commons Clause): the lessons and numbers in `vault/03 3D Assets and Models/Real Cars From Photos.md`, in our own words. No code, text or pictures are copied; the skill is installed separately.
- **AshExplained/roblox-skills:** also the inspiration for the planning structure of some vault guides, whose text is original (`vault/README.md`). The skills themselves are bundled, see above.
- **izzyfrm/roblox-ai:** reference categories linked from `vault/10 Reference Workflows/Roblox AI External Library.md`. External images are not included.
- **Roblox Creator Documentation:** the source for the scale (1 stud = 28 cm), avatar sizes and Blender export settings cited in `docs/`.
- **HonzaVCX/roblox-blender-import-kit** (https://github.com/HonzaVCX/roblox-blender-import-kit, MIT): ideas for the exporter's warnings and for choosing what ships. The checks in `blender/devos_asset.py` are written from scratch; no code is copied.
- **Community Discord research** (`docs/research/DISCORD_COMMUNITY_RESEARCH.md`): patterns summarised in our own words and marked as creator claims. No files from these communities are included.

## Tools (installed separately, not bundled)

Rojo, StyLua, Selene, luau-lsp and Rokit (open-source projects by their authors); Luau (Roblox); Blender (Blender Foundation, GPL); Obsidian and its community plugins (listed in `vault/.obsidian/community-plugins.json`).

## Trademarks

Roblox and Roblox Studio are trademarks of Roblox Corporation. This project is not affiliated with or endorsed by Roblox. The game names in `vault/01 Games` are used only to refer to those games.
