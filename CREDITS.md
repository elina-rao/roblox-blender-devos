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

## Credited, not bundled

- **AshExplained/roblox-skills:** inspiration for the planning structure of some vault guides. The text is original (`vault/README.md`).
- **izzyfrm/roblox-ai:** reference categories linked from `vault/10 Reference Workflows/Roblox AI External Library.md`. External images are not included.
- **Roblox Creator Documentation:** the source for the scale (1 stud = 28 cm), avatar sizes and Blender export settings cited in `docs/`.
- **Community Discord research** (`docs/research/DISCORD_COMMUNITY_RESEARCH.md`): patterns summarised in our own words and marked as creator claims. No files from these communities are included.

## Tools (installed separately, not bundled)

Rojo, StyLua, Selene, luau-lsp and Rokit (open-source projects by their authors); Luau (Roblox); Blender (Blender Foundation, GPL); Obsidian and its community plugins (listed in `vault/.obsidian/community-plugins.json`).

## Adapted material

- `hooks/scripts/luau-rules.tsv` and `hooks/scripts/luau-check.sh`: a Luau pitfall checker. The rules and code were written for this repo; the idea of a per-write Luau checker with a rules table is inspired by the "fwjelaa vault" hook by fwjelaa (FWJ STUDIOS), licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No code was copied.
- The remote-review procedure in `.claude/skills/luau-engineering/SKILL.md` was written independently; fwjelaa's `fwjelaa-secure-remotes` skill (CC BY 4.0) was read as a comparison.

## Trademarks

Roblox and Roblox Studio are trademarks of Roblox Corporation. This project is not affiliated with or endorsed by Roblox. The game names in `vault/01 Games` are used only to refer to those games.
