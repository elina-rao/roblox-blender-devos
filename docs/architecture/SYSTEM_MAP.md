# System Map and Source of Truth

Also covers: FINAL_PROPOSED_SYSTEM_MAP, OBSIDIAN_GITHUB_SOURCE_OF_TRUTH, REPOSITORY_STRUCTURE_AND_POLICY.

## 1. The system

```mermaid
graph TD
  User --> CC[Claude Code session]
  CC -->|always| Core[CLAUDE.md core, ~40 lines]
  CC -->|when relevant| Skills[5 skills in .claude/skills]
  Skills -->|named sections only| Docs[docs/ standards, workflows, pipeline, research]
  Skills -->|vault.py search + read| Vault[(Reference vault, Obsidian, read-only)]
  Skills --> Tpl[roblox-template: Rojo + Luau + tests]
  Skills --> Bl[blender/devos_asset.py]
  Tpl -->|copy| Game[Game repo ~/Developer/game]
  Bl -->|FBX/GLB + sidecar| Game
  Game -->|rojo serve| Studio[Roblox Studio test place]
  Art[~/Developer/art-source .blend] --> Bl
```

| Level | What | Loaded |
|---|---|---|
| 1 Core | `CLAUDE.md` | Every session in this repo |
| 2 Skills | `roleplay-systems`, `building-design`, `luau-engineering`, `blender-roblox`, `vault-research` | Name + description always; body when the task matches |
| 3 References | `docs/standards`, `docs/workflows`, `docs/pipelines`, vault sections | Only the section a skill names |
| 4 Research | `docs/research`, web, Context7 `/roblox/creator-docs`, Roblox Studio MCP best practices | When a fact may be outdated |
| 5 Master architecture | `docs/architecture`, `docs/reports` | System-level work only |

## 2. Where each kind of information lives

| Category | Owner (canonical) | Examples | Notes |
|---|---|---|---|
| Reference knowledge | **Active Obsidian vault** (`~/Documents/Roblox-DevOS-Vault`); published copy in `vault/` (ADR-23) | Game profiles, API notes, LihFolk V2 | Changes for both are compared and applied to each; `11 LihFolk V2` is read-only |
| Personal notes, learning, private project ideas | **Obsidian** (personal vault) | Journals, school, private research | Never in any repo |
| Dev OS source | **Git: this repo** | Core instructions, skills, standards, workflows, scripts, template, tests | Local Git now; GitHub remote pending approval |
| Game code, specs, test records, exports | **Git: one repo per game** | `src/`, `docs/`, `art/exports/` | Created from `roblox-template/` |
| `.blend` sources | **Local disk + backup** (`~/Developer/art-source/`) | Large binaries | Not in Git (ADR-06) |
| Temporary staging, caches, builds | **Local only** | scratch folders, `.rbxl` builds, `roblox.yml` | Git-ignored |
| Third-party packs | **External, stays where downloaded** | folk-*, roblox-map-builder, SyphoDev | Licences forbid or limit redistribution |

**Mirrors: none.** Nothing is synced automatically between Obsidian and Git. `vault/` is a published copy, updated by hand after comparing (ADR-23). If a note needs to become a standard, copy it once into `docs/`, credit the source, and from then on the repo copy is canonical. No two-way sync exists or should be added without a tested conflict process.

Obsidian can still *read* the repo: open `~/Developer/roblox-blender-devos/docs` as its own vault if wanted. That is a view, not a mirror.

## 3. Repository structure

```
roblox-blender-devos/
├── CLAUDE.md                 core instructions (level 1)
├── README.md  CHANGELOG.md  .gitignore  .gitattributes
├── .claude/skills/           5 skills (level 2)
├── docs/
│   ├── README.md             map of every document
│   ├── standards/            building and interior standard
│   ├── workflows/            planning, reference-to-Roblox
│   ├── pipelines/            Blender → Roblox
│   ├── research/             roleplay research
│   ├── architecture/         this file, decisions, git policy
│   └── reports/              audits, inventory, verification
├── blender/                  devos_asset.py + tests
├── roblox-template/          Rojo game template + Luau tests
└── scripts/check.sh          every check in one command
```

The numbered-folder layout (`01-CORE/` …) from the mission brief was not used: Claude Code finds skills only under `.claude/skills/`, and plain names are easier to reference from skills.

## 4. Repository policy

- **Purpose:** the reusable Dev OS. Not a game, not the vault, not personal notes.
- **What may enter:** original text and code by the user/Claude; third-party files only with a licence that allows redistribution, with attribution kept.
- **What never enters:** secrets, tokens, `.env` files, personal or school notes, Discord exports, downloaded ZIPs, proprietary packs, `.blend` files, build output.
- **Licence:** none added yet. A repository licence needs the user's decision on ownership and publishing (see the decisions file).
- **Large files:** none tracked. Exports live in game repos; use Git LFS there only if exports grow past ~50 MB total.
