# Resource Inventory

Date: 2026-12-14. Also covers: LOCAL_RESOURCE_PROGRESS, EXISTING_RESOURCE_COMPARISON, RESOURCE_DISCOVERY_REGISTER, PROMPT_ENGINEERING_EVALUATION, EXTERNAL_VAULT_INTELLIGENCE.
Method: archive listings and licence files read; nothing executed. This public version lists only openly published resources; packs with restricted licences were assessed but are not named or included.

## Decision table

| Resource | Licence | Decision | Why |
|---|---|---|---|
| Roblox Obsidian Vault 2.5.0 (Filhao2019) | MIT | **ADOPT** (bundled as `vault/`) | Broad reference base with a search tool |
| LihFolk Vault V2 | CC BY 4.0 | **ADOPT** (inside `vault/11 LihFolk V2`) | Deep engineering library, credited |
| `filhao-*` persona skills from the vault | MIT | **Superseded** | Depend on a missing config and Windows paths; replaced by this repo's five skills |
| A prompt-builder skill (research first, then one self-contained prompt) | no licence file | **Use, not bundled** | Its "Done when" checks and pitfalls list match this OS; called only on request |
| rbx-dom | MIT | **WATCH** | Rojo already embeds it |
| Roblox Place CI/CD demo (Roblox) | MIT | **ADAPT** | Same code-only layout as `roblox-template/`; its Open Cloud test runner is the path for engine tests in CI |
| Flux (kohltastrophe, UI library for Luau) | MIT | **WATCH** | Reactive UI library with a bundled agent skill. Partly inspected 2026-12-15 (licence, README, scan; not run). Not bundled. Needs a Studio test before use (newer Luau syntax) |
| Ouro (kohltastrophe, Luau VM in Luau) | MIT (+ Roblox and Lua.org notices) | **WATCH** | Low relevance; partly inspected 2026-12-15; not bundled |
| Animation skill repos | MIT | **ADOPT when animating** | Not needed yet |
| Map and VFX skill packs with "credit, no selling" terms | custom | **Reference only** | Not copied into this repo |
| Asset packs with proprietary or no-redistribution licences | proprietary | **Local use only, never committed** | Blocked by `.gitignore` and `CLAUDE.md` rule 7 |

## Prompt-builder evaluation

What works well:
1. Two research lanes: what the user means, and how it is done well.
2. Asks only what research could not settle, in one batch.
3. A fixed prompt structure ending in "Done when" checks a person can run.
4. A dry run as the receiving agent before delivering.

Adopted: the "Done when" checks (planning workflow §10) and trust labels (`CLAUDE.md` rule 4). Not adopted as defaults: image downloading and a ~70k-token deep mode.
