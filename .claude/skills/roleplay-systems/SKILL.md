---
name: roleplay-systems
description: 'Design or review systems for a realistic Roblox city roleplay game: jobs, police, EMS, fire, crime, dispatch/MDT, economy, housing, vehicles, permissions, onboarding. Use for "RP game", "police system", "economy balance", "job design", "why is my server empty", or planning an RP feature.'
---
Paths below are relative to the Dev OS root. In the Claude Code plugin that is `${CLAUDE_PLUGIN_ROOT}`. Otherwise it is the folder that contains the `.claude/skills/` folder this file is in.

# Roleplay systems

1. Read `docs/research/ROLEPLAY_GAME_DEVELOPMENT_RESEARCH.md` §1–2 (always) and the § for the topic (economy §3, engineering §4, build order §5).
2. Search the vault for the system (`vault-research`), e.g. "police systems", "MDT dispatch". Read the matching note in `12 Roleplay Systems/`.
3. For any feature, write before code:
   - **Scene it creates** for which roles, and what the other roles get from it.
   - **Loop**: trigger → action → reward/consequence → link to dispatch or economy.
   - **Server state** it owns and every **remote** with its checks (type, allowlist, rate, distance, permission).
   - **Abuse cases** (exploit and griefing) and the rule that stops each.
   - **Cost**: build effort, maintenance, performance. Drop the feature if gameplay value is low.
4. Economy changes: give income per hour and sink per hour numbers, not adjectives.
5. Implementation goes to `luau-engineering`; buildings for the feature go to `building-design`.
6. End with a 2+ client playtest plan. Label output `planned` until it runs.
